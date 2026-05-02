type SeoOptions = {
  title: string;
  description: string;
  canonicalPath: string;
};

function setMeta(name: string, content: string) {
  let tag = document.querySelector(`meta[name="${name}"]`);

  if (!tag) {
    tag = document.createElement("meta");
    tag.setAttribute("name", name);
    document.head.appendChild(tag);
  }

  tag.setAttribute("content", content);
}

function setProperty(property: string, content: string) {
  let tag = document.querySelector(`meta[property="${property}"]`);

  if (!tag) {
    tag = document.createElement("meta");
    tag.setAttribute("property", property);
    document.head.appendChild(tag);
  }

  tag.setAttribute("content", content);
}

function setCanonical(url: string) {
  let link = document.querySelector(`link[rel="canonical"]`);

  if (!link) {
    link = document.createElement("link");
    link.setAttribute("rel", "canonical");
    document.head.appendChild(link);
  }

  link.setAttribute("href", url);
}

export function applySeo(options: SeoOptions) {
  const base = "http://localhost:5175";
  const canonical = `${base}${options.canonicalPath}`;

  document.title = options.title;

  setMeta("description", options.description);
  setMeta("robots", "index, follow");

  setProperty("og:title", options.title);
  setProperty("og:description", options.description);
  setProperty("og:type", "website");
  setProperty("og:url", canonical);

  setCanonical(canonical);
}
