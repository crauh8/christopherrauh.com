# christopherrauh.com

Static personal website for Christopher Rauh, ready for GitHub Pages.

- `index.html` – the whole site (one page, no build step)
- `CNAME` – custom domain for GitHub Pages
- `.nojekyll` – serve files as-is
- `assets/portrait.jpg` – portrait photo (add this file; the page shows initials until it exists)

## Publish on GitHub Pages
1. Push these files to the root of a repository's `main` branch.
2. Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
3. Custom domain: `christopherrauh.com`, then tick "Enforce HTTPS" once the certificate is issued.

## DNS at your domain registrar
- Apex `christopherrauh.com`: four A records to 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
- `www`: CNAME to `<github-username>.github.io`
