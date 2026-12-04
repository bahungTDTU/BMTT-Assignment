# U6 accessibility review

Tested on 2026-12-05 through the isolated staging HTTPS endpoint in Microsoft Edge 158.0.4370.45. Axe-core 4.14.1 ran WCAG A and AA tags through WCAG 2.2 and selected best-practice rules. The review covers the tested browser and screens. Native screen-reader output, physical mobile devices and other browser engines were outside this review.

## Coverage and outcomes

| Check | Scope | Result |
|---|---|---|
| Automated accessibility | 20 states at 1440×900 and 390×844, including sign-in and its error, each role's workspace, student record and transcript views, grade form and its error, audit history and detail, sessions, accounts and creation forms | 40/40 pairs with zero axe violations, zero incomplete results and no page-level horizontal overflow after the fix. |
| Target size | Student records and Accounts tables at 390 px | The initial pass flagged two screens. The row links now have a 28 CSS px minimum height and spacing. The original violations cleared and the browser regression verifies a minimum 24×24 CSS px box for registrar actions. |
| Keyboard and focus | Sign-in and Registrar workspace at both widths | Tab reaches the visibly focused Skip to content link. Enter moves focus to the main landmark. |
| Labels and error association | Sign-in error and an out-of-range grade | Login exposes its generic message as an alert. The grade input exposes `aria-invalid` and `aria-describedby` pointing to its validation message. |
| Text contrast | Computed colors on the sign-in button and intro label | 7.73:1 and 9.59:1 against their respective backgrounds. |
| Reflow at 320 CSS px | Student transcript, student records, audit list and audit detail | No page-level horizontal overflow in these four probes. Wide data tables can scroll inside their own region. |
| Browser history and role boundaries | Student logout and Lecturer-to-Administrator role switch | Chrome-family Back navigation could not recover a usable transcript or roster. Protected responses supplied `no-store`, and the previous roster resulted in HTTP 403 after switching roles. |

Sixteen scripted checks supplemented the axe run. The desktop and mobile student records screenshots and mobile grade-error screenshot were also inspected visually. The review maps to selected criteria for contrast, reflow, keyboard operation, visible focus, error identification and minimum target size. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [axe-core rule scope](https://github.com/dequelabs/axe-core) · [U6 results and screenshots](../../evidence/enterprise/README.md#u6)

## Repeat the review

Build the [local staging profile](operations-runbook.md) with the synthetic demo fixtures. Install `axe-core@4.14.1` in an ignored directory and use the Playwright browser already installed for the repository tests.

```sh
npm install --prefix .local/u6-a11y --ignore-scripts --no-audit --no-fund --no-package-lock axe-core@4.14.1
PIN=$(openssl x509 -in .local/u6-full-tls/loopback.crt -pubkey -noout |
      openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | openssl base64 -A)
python scripts/audit_staging_accessibility.py --port 58774 --tls-pin "$PIN" \
  --env-file .local/u6-full.env --axe .local/u6-a11y/node_modules/axe-core/axe.min.js \
  --output .local/u6-a11y-repeat
```

On Windows, write the DER public key to a file with `openssl pkey -pubin -outform DER -out` before calculating and Base64-encoding its SHA-256 with PowerShell. The script scopes its browser trust exception to that certificate public-key pin and connects only to loopback.
