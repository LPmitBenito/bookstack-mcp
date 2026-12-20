# Existing BookStack MCP solutions

Registry and repository check performed 2026-12-20. GitHub push dates and archived status below are from GitHub's repository API. Package versions are the current metadata returned by npm at check time. These facts can change; recheck before release.

| Project | Source and maintenance signal | Publicly described scope | Position of this project |
|---|---|---|---|
| [ttpears/bookstack-mcp](https://github.com/ttpears/bookstack-mcp) | GitHub; not archived; pushed 2026-12-19 | TypeScript; broad search/read/write tools, stdio and HTTP, Markdown export, write defaults and additional integrations | This project is a Python package focused on a compact page workflow and environment-based setup. |
| [pacyworld/bookstack-mcp](https://github.com/pacyworld/bookstack-mcp) | GitHub; not archived; pushed 2026-12-02 | PHP; multi-instance management, 58 tools in its README, Markdown output | This project uses Python, the official MCP SDK, and one configured BookStack instance. |
| [pnocera/bookstack-mcp-server](https://github.com/pnocera/bookstack-mcp-server) | GitHub; not archived; pushed 2026-10-25 | TypeScript; broad BookStack access, HTTP and stdio options, concurrency-aware write guidance | This project stays page-centered and uses stdio by default. |
| [oculairmedia/Bookstack-MCP](https://github.com/oculairmedia/Bookstack-MCP) | GitHub; not archived; pushed 2026-04-07 | Python FastMCP, consolidated content tools and image-gallery workflows | This project exposes separate, narrow tools for search, reading, hierarchy and page writes. |
| [@johannes.latzel/bookstack-mcp](https://www.npmjs.com/package/@johannes.latzel/bookstack-mcp) | npm; version 0.2.0 returned by registry metadata | Stdio and HTTP, configuration and REPL workflows | This project is installable as a Python CLI through uv. |
| [@iflow-mcp/yellowgg2-mcp-bookstack](https://www.npmjs.com/package/@iflow-mcp/yellowgg2-mcp-bookstack) | npm; version 1.0.0 returned by registry metadata | Search and page retrieval with pagination and HTML-to-text conversion | This project also includes hierarchy browsing and explicitly opt-in page writes. |
| [io.github.drbelt27/bookstack-mcp](https://github.com/drbelt27/bookstack-mcp) | Official MCP Registry; status active, version 0.16.0 returned by registry API | OCI distribution, stdio transport, search/read/edit using a user's BookStack permissions | This project is a Python source distribution with FastMCP and a local stdio CLI. |

## Name availability

The GitHub repository name `bookstack-mcp` is already used, including by the repository that hosts this project. PyPI JSON returned HTTP 404 for both `bookstack-mcp` and `bookstack-mcp-python` on 2026-12-20. The package name used here is `bookstack-mcp-python`; check again immediately before publishing.

## Design scope

Several existing projects already provide broad BookStack MCP access, and an active entry exists in the official MCP Registry. This project does not claim to fill a missing core capability. Its specific contribution is a small Python distribution using FastMCP, async httpx and Pydantic, with read-only-by-default page-oriented tools, explicit pagination and truncation, optional page writes, and no delete tool in v0.1. No comparative performance or adoption claims are made.
