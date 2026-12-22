# Blog API (FastAPI Backend)

A RESTful backend API for a blogging platform built with **FastAPI** and **SQLAlchemy**.

> **Note on Project Scope:** Authentication/Authorization and Database Migrations (Alembic) are intentionally excluded for this stage to focus on core backend concepts, data modeling, CRUD operations, routing, and Pydantic validation.

---

## Database Schema & Models

Based on the ERD schema, the database consists of three main entities with relationships and enums:

### Enums
- **`user_role`**: `admin`, `author`, `reader` (or standard role types)
- **`post_status`**: `draft`, `published`, `archived`

### Entities & Relationships
1. **Users (`users`)**
   - `id`: Integer (Primary Key)
   - `username`: String(50), Unique, Not Null
   - `email`: String(255), Unique, Not Null
   - `password_hash`: String(255), Not Null
   - `role`: Enum (`user_role`), Not Null
   - `created_at`: DateTime (Timezone-aware), Not Null
   - `updated_at`: DateTime (Timezone-aware), Not Null
   - `deleted_at`: DateTime (Timezone-aware), Nullable (Soft Delete)

2. **Posts (`posts`)**
   - `id`: Integer (Primary Key)
   - `author_id`: Integer, Foreign Key -> `users.id`, Not Null
   - `title`: String(200), Not Null
   - `slug`: String(200), Unique, Not Null
   - `content`: Text, Not Null
   - `status`: Enum (`post_status`), Not Null (Default: `draft`)
   - `published_at`: DateTime (Timezone-aware), Nullable
   - `created_at`: DateTime (Timezone-aware), Not Null
   - `updated_at`: DateTime (Timezone-aware), Not Null
   - `deleted_at`: DateTime (Timezone-aware), Nullable (Soft Delete)

3. **Comments (`comments`)**
   - `id`: Integer (Primary Key)
   - `post_id`: Integer, Foreign Key -> `posts.id`, Not Null
   - `user_id`: Integer, Foreign Key -> `users.id`, Not Null
   - `body`: Text, Not Null
   - `created_at`: DateTime (Timezone-aware), Not Null
   - `updated_at`: DateTime (Timezone-aware), Not Null
   - `deleted_at`: DateTime (Timezone-aware), Nullable (Soft Delete)

---

## 📁 Recommended Project Structure

This modular structure separates concerns (routing, schemas, database models, business logic/CRUD, and configuration) following standard FastAPI best practices:

```text
blog-api/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app instantiation & router registration
│   ├── config.py                # App settings & environment variables
│   ├── database.py              # SQLAlchemy engine, sessionmaker & Base
│   ├── dependencies.py          # Shared FastAPI dependencies (e.g. get_db)
│   ├── models/                  # SQLAlchemy ORM Models
│   │   ├── __init__.py
│   │   ├── user.py              # User model & user_role enum
│   │   ├── post.py              # Post model & post_status enum
│   │   └── comment.py           # Comment model
│   ├── schemas/                 # Pydantic Schemas (Request/Response DTOs)
│   │   ├── __init__.py
│   │   ├── user.py              # UserCreate, UserUpdate, UserResponse
│   │   ├── post.py              # PostCreate, PostUpdate, PostResponse
│   │   └── comment.py           # CommentCreate, CommentUpdate, CommentResponse
│   ├── crud/                    # Reusable CRUD database helper functions
│   │   ├── __init__.py
│   │   ├── crud_user.py
│   │   ├── crud_post.py
│   │   └── crud_comment.py
│   └── api/
│       ├── __init__.py
│       └── v1/
│           ├── __init__.py
│           ├── router.py        # Combines all endpoint routers
│           └── endpoints/
│               ├── __init__.py
│               ├── users.py     # User endpoints
│               ├── posts.py     # Post endpoints
│               └── comments.py  # Comment endpoints
├── tests/                       # Unit and integration tests
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_users.py
│   ├── test_posts.py
│   └── test_comments.py
├── .gitignore
├── pyproject.toml
└── README.md
```

---

## 🌐 API Endpoints Specification

### 1. Users (`/api/v1/users`)

| Method | Endpoint | Description | Request Body | Response |
|---|---|---|---|---|
| `POST` | `/api/v1/users/` | Create a new user | `UserCreate` | `201 Created` (`UserResponse`) |
| `GET` | `/api/v1/users/` | List all active users (supports `skip`, `limit`) | None | `200 OK` (`list[UserResponse]`) |
| `GET` | `/api/v1/users/{user_id}` | Get user by ID | None | `200 OK` (`UserResponse`) |
| `PATCH` | `/api/v1/users/{user_id}` | Update user details (username, email, role) | `UserUpdate` | `200 OK` (`UserResponse`) |
| `DELETE` | `/api/v1/users/{user_id}` | Soft delete user (sets `deleted_at`) | None | `204 No Content` |
| `GET` | `/api/v1/users/{user_id}/posts` | List all posts by a specific user | None | `200 OK` (`list[PostResponse]`) |

---

### 2. Posts (`/api/v1/posts`)

| Method | Endpoint | Description | Query / Request Body | Response |
|---|---|---|---|---|
| `POST` | `/api/v1/posts/` | Create a new post | `PostCreate` (includes `author_id`, `title`, `content`, `status`) | `201 Created` (`PostResponse`) |
| `GET` | `/api/v1/posts/` | List posts (filtered by `status`, `author_id`, pagination) | Query params: `status`, `author_id`, `skip`, `limit` | `200 OK` (`list[PostResponse]`) |
| `GET` | `/api/v1/posts/{post_id}` | Get post by ID | None | `200 OK` (`PostResponse`) |
| `GET` | `/api/v1/posts/slug/{slug}` | Get post by unique slug | None | `200 OK` (`PostResponse`) |
| `PATCH` | `/api/v1/posts/{post_id}` | Update post content, title, or status | `PostUpdate` | `200 OK` (`PostResponse`) |
| `DELETE` | `/api/v1/posts/{post_id}` | Soft delete post (sets `deleted_at`) | None | `204 No Content` |
| `GET` | `/api/v1/posts/{post_id}/comments` | List comments for a post | Query params: `skip`, `limit` | `200 OK` (`list[CommentResponse]`) |
| `POST` | `/api/v1/posts/{post_id}/comments` | Create a comment under a post | `CommentCreate` (includes `user_id`, `body`) | `201 Created` (`CommentResponse`) |

---

### 3. Comments (`/api/v1/comments`)

| Method | Endpoint | Description | Request Body | Response |
|---|---|---|---|---|
| `GET` | `/api/v1/comments/{comment_id}` | Get comment by ID | None | `200 OK` (`CommentResponse`) |
| `PATCH` | `/api/v1/comments/{comment_id}` | Update comment body | `CommentUpdate` | `200 OK` (`CommentResponse`) |
| `DELETE` | `/api/v1/comments/{comment_id}` | Soft delete comment (sets `deleted_at`) | None | `204 No Content` |

---

## 🛠️ Getting Started (Local Development)

### 1. Install Dependencies
```bash
uv sync
```

### 2. Run the Development Server
```bash
uv run fastapi dev app/main.py
```

### 3. Interactive API Documentation
Once running, open your browser and navigate to:
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
