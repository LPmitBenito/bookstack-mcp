# Example conversations

1. “Find our travel policy in BookStack and list the matching locations.” The assistant uses `search`, then reads the relevant page with `get_page`.
2. “What chapters and pages are in book 12?” The assistant uses `get_book_structure` and summarizes the returned hierarchy.
3. “Create a reviewed release checklist page in book 4 with these steps.” With write mode deliberately enabled, the assistant uses `create_page`; a person verifies the resulting page in BookStack.
