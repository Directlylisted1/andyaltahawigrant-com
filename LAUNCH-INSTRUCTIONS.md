# andyaltahawigrant.com, launch instructions

The site is now a static build, deployed to Render, exactly like andyaltahawi.org,
andyaltahawilaw.com and andyaltahawiattorney.com. The WordPress theme in
`..\altahawi-grant\` (outside this repository) is the old site and is kept only as a reference.

| Path | What it is |
|---|---|
| `render\site\` | The published website. This is what Render serves. |
| `render\content\` | The editable page bodies, one HTML file per page. |
| `render\tools\build.py` | Builds `site\` from `content\` and `tools\meta.json`. |
| `render\tools\meta.json` | Page titles, paths, meta descriptions and canonical URLs. |
| `render\tools\qa.py` | The gate. Run it before every deploy. |
| `render\tokens.css`, `render\base.css` | The design system the stylesheet imports. |
| `..\altahawi-grant\` | The old WordPress theme, outside the repository, reference only. |

## Editing and rebuilding

1. Edit a page body in `render\content\`, or a title or description in
   `render\tools\meta.json`.
2. Rebuild and check, from `C:\httpsandyaltahawigrant.com\render`:

```powershell
python tools/build.py; if ($?) { python tools/qa.py }
```

`qa.py` must print `QA OK` with no warnings. It checks that all 13 live URLs still
resolve, that every internal link and asset exists, that each page has exactly one
canonical tag, that the five cross-domain canonicals still point at andyaltahawi.com,
that every source paragraph survived the build, that no page contains an em dash, an
en dash or a spaced hyphen, that WhatsApp and the email address appear on every page,
and that capital language carries the issuer-directed framing.

3. Preview locally:

```powershell
python -m http.server 4896 --directory C:/httpsandyaltahawigrant.com/render/site
```

## First deployment to Render

**Status, 2026-12-27, later:** steps A to E are done. Nameservers moved to GoDaddy (`ns19/ns20.domaincontrol.com`), the zone there carries A `@` to `216.24.57.1` and CNAME `www` to `andyaltahawigrant-com.onrender.com`, and both hostnames are added in Render. Propagation is in progress. Email forwarding for the domain is not wanted (owner's decision, 2026-12-27): no mailboxes or addresses exist on andyaltahawigrant.com, the zone carries no MX record, and every email path on the site (the contact form's mail handoff and every mail link) goes to info@directlylisted.com. Steps A to C were done earlier in the day. The repository is `Directlylisted1/andyaltahawigrant-com`, the Render service is `andyaltahawigrant-com` (`srv-dcokqgvlk1mc73f8683g`), and the site is live and verified at `https://andyaltahawigrant-com.onrender.com`. Steps D to H remain: they move the real domain and are the only steps that affect visitors.

### A. Put the build in a repository

From `C:\httpsandyaltahawigrant.com\render`:

```powershell
git init; git add -A; git commit -m "Static andyaltahawigrant.com, Broadside design"
```

Then create an empty GitHub repository named `andyaltahawigrant-com` under the
`Directlylisted1` account and push to it:

```powershell
git remote add origin https://github.com/Directlylisted1/andyaltahawigrant-com.git; git branch -M main; git push -u origin main
```

### B. Create the Render static site

1. Render dashboard, **New**, **Static Site**.
2. Connect the `Directlylisted1/andyaltahawigrant-com` repository.
3. Settings:
   - **Name**: `andyaltahawigrant-com`
   - **Branch**: `main`
   - **Root Directory**: leave blank
   - **Build Command**: leave blank, the output is committed
   - **Publish Directory**: `site`
4. **Create Static Site**. Note the URL it gives you, which will look like
   `https://andyaltahawigrant-com.onrender.com`.

### C. Test on the Render URL before touching DNS

Open the `.onrender.com` URL and walk every page: home, about, giving, founder,
legal practice, banking history, practice today, credentials, gallery, SEC comments,
sitemap, terms, contact. Check the WhatsApp button and the email button on a phone
as well as a desktop. The old site stays live on SiteGround throughout this step.

### D. Add the custom domain in Render

1. In the static site, **Settings**, **Custom Domains**, **Add Custom Domain**.
2. Add `andyaltahawigrant.com` and then `www.andyaltahawigrant.com`.
3. Render shows the DNS records it wants. They will be the two below.

### E. Move DNS to GoDaddy and point it at Render

The domain is registered at GoDaddy, but as of 2026-12-27 its nameservers were
`ns1/ns2.siteground.net`, so the zone lived at SiteGround. SiteGround is being
discontinued, so the zone moves to GoDaddy. There are no mailboxes on the domain
(checked in Site Tools, Email Accounts: none), so nothing at SiteGround needs
carrying over except the two web records, rebuilt to point at Render.

1. **GoDaddy, Domain Portfolio, andyaltahawigrant.com, DNS, Nameservers**: change to
   GoDaddy's default nameservers. GoDaddy then creates a default zone for the domain.
2. **GoDaddy, DNS Records**: set these, and delete any parked or forwarding records
   GoDaddy added for `@` and `www`:

| Type | Name | Value | TTL |
|---|---|---|---|
| A | `@` | `216.24.57.1` | 600 |
| CNAME | `www` | `andyaltahawigrant-com.onrender.com` | 600 |

3. No email on the domain: the owner decided against mailboxes or forwarding for
   andyaltahawigrant.com. The site itself sends everything to `info@directlylisted.com`.
4. Before any of this, add both hostnames in Render under the static site's
   **Settings, Custom Domains**, so Render accepts the traffic and issues certificates.

A nameserver change can take up to 48 hours to reach every resolver. During that
window some visitors still see SiteGround and some see Render; both serve the site,
so there is no downtime as long as SiteGround stays up until propagation is done.
Check with:

```powershell
nslookup -type=NS andyaltahawigrant.com
```

```powershell
nslookup andyaltahawigrant.com
```

When `nslookup` shows GoDaddy nameservers and `216.24.57.1` from more than one
network, SiteGround can be cancelled.

### F. SSL

Render issues the certificate automatically once DNS resolves to it. In
**Custom Domains** both entries should turn to **Certificate Issued**. If one
stays pending for more than an hour, press **Verify** again. Do not cancel the
SiteGround plan until both certificates are issued and every page loads over
https on the real domain.

### G. Search Console

The Google verification file `google22e8f855b2546f59.html` is copied into the
build, so ownership carries over with no further action. After the cutover,
submit `https://andyaltahawigrant.com/sitemap.xml` in Search Console and use
**URL Inspection, Request Indexing** on the home page.

`wp-sitemap.xml` is published alongside `sitemap.xml` with the same contents, so
any link indexed under the old WordPress sitemap keeps resolving.

## SEO notes

All 13 URLs are unchanged from the WordPress site, so no redirects are needed.
Five pages deliberately carry a cross-domain canonical to andyaltahawi.com
(legal practice, banking history, practice today, credentials, SEC comments),
which is the existing duplicate-content guard. `qa.py` fails the build if any of
those are lost. Titles are unchanged, because they are the indexed strings. Meta
descriptions were shortened to between 124 and 157 characters; the originals are
kept in `meta.json` under `description_old`.

## Rolling back

Until SiteGround is cancelled, rolling back is one change at GoDaddy: set the
nameservers back to `ns1.siteground.net` and `ns2.siteground.net`. The SiteGround
zone is untouched and still points at the WordPress site. After SiteGround is
cancelled there is no old site to roll back to; fix forward on Render instead.
