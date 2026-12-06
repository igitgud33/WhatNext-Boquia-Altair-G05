# WhatNext

**WhatNext** is a web-based personal media backlog management system that allows users to organize and track their games, movies, and books in one centralized platform.

Instead of maintaining separate lists across different platforms, users can manage their media collections, monitor their progress, and keep track of what they plan to experience next.

## Live Demo

[WhatNext – Live Website](https://whatnext-yuiy.onrender.com)

## Features

- **User Authentication** – Register, log in, and securely manage user accounts.
- **Media Catalog** – Browse a shared catalog of games, movies, and books.
- **Media Management** – Add, view, edit, and delete media entries (subject to user permissions).
- **Search and Filtering** – Search for media titles and filter entries by backlog status.
- **Personal Backlog** – Organize media using statuses:
  - Wishlisted
  - In Progress
  - On Hold
  - Dropped
  - Completed
- **Ratings and Reviews** – Record personal ratings and reviews for media.
- **Dashboard Analytics** – View basic statistics and progress summaries.
- **Collection Statistics** – Monitor information about your personal media collection.
- **Media Covers** – Upload and display cover images.

## Technologies Used

| Category | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Database | PostgreSQL |
| Media Storage | Cloudinary |
| Static File Serving | WhiteNoise |
| Deployment | Render |

## Installation and Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/igitgud33/WhatNext-Boquia-Altair-G05.git
   ```

2. Navigate to the project directory:

   ```bash
   cd WhatNext-Boquia-Altair-G05/whatnext
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Configure your environment variables in a `.env` file. Refer to the project's required settings for database, Django, and Cloudinary configuration.

6. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

7. Start the development server:

   ```bash
   python manage.py runserver
   ```

8. Open the local development address:

   ```text
   http://127.0.0.1:8000/
   ```

## Project Repository

[GitHub – WhatNext](https://github.com/igitgud33/WhatNext-Boquia-Altair-G05)


