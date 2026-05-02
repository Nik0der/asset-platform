from fastapi import FastAPI, Depends, HTTPException, status, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, StreamingResponse

from models import Role, PublicUser
from schemas.auth import LoginRequest, RefreshRequest, LogoutRequest, TokenPair, MeResponse
from schemas.assets import AssetCreateRequest, AssetUpdateRequest, SortBy, SortDir
from deps import (
    get_auth_service,
    get_asset_service,
    get_file_service,
    get_current_user,
    require_roles,
    get_user_repository,
    get_external_weather_service,
)
from services.auth_service import AuthService
from services.asset_service import AssetService
from services.file_service import FileService
from services.external_weather_service import ExternalWeatherService
from repositories.user_repository import UserRepository


app = FastAPI(title="Asset Platform Lab4")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/ping")
def ping():
    return {"ok": True}


@app.get("/robots.txt")
def robots_txt():
    text = """User-agent: *
Allow: /
Disallow: /admin
Disallow: /login
Sitemap: http://localhost:8000/sitemap.xml
"""
    return Response(content=text, media_type="text/plain")


@app.get("/sitemap.xml")
def sitemap_xml():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>http://localhost:5175/</loc>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>http://localhost:5175/library</loc>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>http://localhost:5175/unity</loc>
    <priority>0.6</priority>
  </url>
  <url>
    <loc>http://localhost:5175/external</loc>
    <priority>0.7</priority>
  </url>
</urlset>
"""
    return Response(content=xml, media_type="application/xml")


@app.get("/seo/jsonld")
def seo_jsonld():
    return {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Asset Similarity",
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": "Web",
        "description": "Веб-приложение для управления ассетами, поиска, фильтрации, файлов и интеграции с Unity.",
        "url": "http://localhost:5175",
    }


@app.get("/external/weather")
async def external_weather(
    latitude: float = Query(default=55.7558, ge=-90, le=90),
    longitude: float = Query(default=37.6173, ge=-180, le=180),
    weather: ExternalWeatherService = Depends(get_external_weather_service),
):
    return await weather.get_weather(latitude=latitude, longitude=longitude)


@app.post("/auth/login", response_model=TokenPair)
def login(body: LoginRequest, auth: AuthService = Depends(get_auth_service)):
    return auth.login(body.username, body.password)


@app.post("/auth/refresh", response_model=TokenPair)
def refresh(body: RefreshRequest, auth: AuthService = Depends(get_auth_service)):
    return auth.refresh(body.refresh_token)


@app.post("/auth/logout")
def logout(body: LogoutRequest, auth: AuthService = Depends(get_auth_service)):
    return auth.logout(body.refresh_token)


@app.get("/auth/me", response_model=MeResponse)
def me(user: PublicUser = Depends(get_current_user)):
    return MeResponse(id=user.id, username=user.username, role=user.role)


@app.get("/assets")
def assets_list(
    search: str = "",
    tag: str = "",
    owner: str = "",
    sort_by: SortBy = "id",
    sort_dir: SortDir = "asc",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=5, ge=1, le=50),
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    asset_service: AssetService = Depends(get_asset_service),
):
    return asset_service.list_assets(
        search=search,
        tag=tag,
        owner=owner,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        page_size=page_size,
    )


@app.get("/assets/{asset_id}")
def assets_get(
    asset_id: int,
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    asset_service: AssetService = Depends(get_asset_service),
):
    return asset_service.get_asset(asset_id)


@app.post("/assets")
def assets_create(
    body: AssetCreateRequest,
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    asset_service: AssetService = Depends(get_asset_service),
):
    asset = asset_service.create_asset(
        name=body.name,
        tags=body.tags,
        description=body.description,
        user=user,
    )
    return {"ok": True, "item": asset}


@app.put("/assets/{asset_id}")
def assets_update(
    asset_id: int,
    body: AssetUpdateRequest,
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    asset_service: AssetService = Depends(get_asset_service),
):
    return {"ok": True, "item": asset_service.update_asset(asset_id, body.name, body.tags, body.description, user)}


@app.delete("/assets/{asset_id}")
def assets_delete(
    asset_id: int,
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    asset_service: AssetService = Depends(get_asset_service),
):
    return asset_service.delete_asset(asset_id, user)


@app.post("/assets/{asset_id}/files")
async def upload_asset_file(
    asset_id: int,
    file: UploadFile = File(...),
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    file_service: FileService = Depends(get_file_service),
):
    uploaded = await file_service.upload_file(asset_id, file, user)
    return {"ok": True, "file": uploaded}


@app.get("/assets/{asset_id}/files")
def list_asset_files(
    asset_id: int,
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    file_service: FileService = Depends(get_file_service),
):
    items = file_service.list_files(asset_id, user)
    return {"items": items, "total": len(items)}


@app.get("/files/{file_id}/download")
def download_file(
    file_id: int,
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    file_service: FileService = Depends(get_file_service),
):
    data = file_service.get_download_stream(file_id, user)
    file = data["file"]

    headers = {
        "Content-Disposition": f'attachment; filename="{file.original_name}"'
    }

    return StreamingResponse(
        data["body"],
        media_type=file.content_type,
        headers=headers,
    )


@app.delete("/files/{file_id}")
def delete_file(
    file_id: int,
    user: PublicUser = Depends(require_roles(Role.user, Role.admin)),
    file_service: FileService = Depends(get_file_service),
):
    return file_service.delete_file(file_id, user)


@app.put("/users/{username}/role/{role}")
def set_role(
    username: str,
    role: Role,
    admin: PublicUser = Depends(require_roles(Role.admin)),
    users: UserRepository = Depends(get_user_repository),
):
    changed = users.set_role(username, role)

    if not changed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    return {"ok": True, "changed": changed, "by": admin.username}
