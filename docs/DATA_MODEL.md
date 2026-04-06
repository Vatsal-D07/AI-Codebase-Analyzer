# Data Model

## Repository

- `id`
- `name`
- `source_type`
- `source_url`
- `status`
- `root_path`
- `file_count`
- `languages`
- `created_at`

## File Record

- `path`
- `language`
- `size_bytes`

## Planned Future Models

- embedding record
- chat session
- retrieval event
- tool run
- background job

## Chunk

- `id`
- `path`
- `language`
- `kind`
- `start_line`
- `end_line`
- `line_count`
- `char_count`
