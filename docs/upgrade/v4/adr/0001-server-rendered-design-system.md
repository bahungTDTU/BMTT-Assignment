# ADR V4-0001. Server-rendered workspace design

The app uses Django templates with a shared shell and semantic CSS layers. Desktop navigation stays visible. Below 992 CSS px a local script moves the same policy-rendered links into a native modal. A browser without scripting retains visible navigation. Forms remain standard HTTP and require their existing server checks. The script adds password visibility and error-summary focus without storing input.

A shared frontend application would require duplicate route state and client-side data handling. The chosen design keeps scoped queries, rendered authorization and the two-service demo intact. No browser library, asset CDN or new database table is required.

The asset runs only from the existing same-origin static path under CSP. The server preserves form actions, no-store HTML and output escaping. Authenticator setup and recovery artefacts remain private and absent from visual evidence.
