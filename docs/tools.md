# Tools and API routes

Read tools are always registered. Write tools are registered only when `BOOKSTACK_READ_ONLY=false`.

- `search(query, page, count)`: global search.
- `get_page(page_id, offset, limit)`: retrieves page details and returns an HTML content slice with character offset and truncation metadata. Content is read through BookStack’s Markdown export endpoint.
- `list_books`, `list_chapters`, `list_pages`: paginated collections; chapters and pages accept parent filters.
- `get_book_structure(book_id)`: combines book detail, chapters, and pages.
- `create_page(name, markdown, book_id?, chapter_id?)`: exactly one parent.
- `update_page(page_id, name?, markdown?)`: at least one field.
- `append_to_page(page_id, markdown)`: reads the Markdown export first, so existing WYSIWYG content is retained through BookStack conversion; concurrent edits can still be overwritten.

Routes used: `GET /api/search`, `GET /api/pages/{id}`, `GET /api/pages/{id}/export/markdown`, `GET /api/books`, `GET /api/chapters`, `GET /api/pages`, `GET /api/books/{id}`, `POST /api/pages`, `PUT /api/pages/{id}`. Verify exact schemas against the target instance's `/api/docs`, as BookStack versions may differ. The routes follow the official BookStack API conventions and documentation (https://www.bookstackapp.com/docs/admin/api/). The endpoint references were checked against the official documentation. Live smoke tests passed against BookStack v26.12.1 (LinuxServer image `v26.12.1-ls306`), including API token check, search, Markdown export, page create/update/append, pagination, and stdio MCP tool discovery.
