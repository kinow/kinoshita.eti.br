# kinoshita.eti.br

![GitHub Pages](https://github.com/kinow/kinoshita.eti.br/workflows/GitHub%20Pages/badge.svg)

[**kinow**](https://kinoshita.eti.br/) website.

The website is built using HTML and CSS only, without any JavaScript code,
nor cookies.

It is tested for accessibility, and contains Schema.org and Open Graph data
for semantic web integration.

Search provided by [DuckDuckGo](https://duckduckgo.com/). No affiliated links.

## Building

This website is built using [Hugo](https://github.com/gohugoio/). Hugo is a Go
tool, but the custom code added to this website is written using JavaScript,
SCSS, CSS, HTML, and Python for Jupyter notebooks and general scripting.

```bash
$ hugo server --disableFastRender --noHTTPCache --forceSyncStatic --buildDrafts
```

To add new content:

```bash
(
  TITLE="My post's title"
  hugo new content "posts/$(date +%Y-%m-%d)-$(echo "$TITLE" \
    | tr '[:upper:]' '[:lower:]' \
    | sed -E "s/'//g; s/[^a-z0-9]+/-/g; s/^-|-$//g").md"
)
```

## License

Parts of the blog and source code are licensed under the Commons Creative Attribution 4.0 International (CC BY 4.0).

Get in touch to know more about licensing for the art and text.
