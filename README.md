# Dot Cloud

Dot Cloud is a lightweight, interactive web visualization tool designed to map the hidden connections of the internet. Built with a robust **FastAPI** backend and a responsive frontend, existing as a modern single-page application, it allows users to input any starting URL and watch as the system crawls through links, generating a dynamic graph of connected pages in real-time. Whether you're analyzing site structure, researching data relationships, or simply exploring the "dot cloud" of the web, this tool provides a clear, visual representation of how digital information connects.

Under the hood, Dot Cloud leverages the speed of Python's asynchronous capabilities to handle concurrent crawling without compromising performance. The project is fully containerized with **Docker**, making it incredibly easy to deploy and run on any machine with a single command. With a clean architecture that separates the heavy lifting of the crawler from the interactive visualization, Dot Cloud serves as both a practical utility for developers and a fascinating window into the complex web of digital content.

## How to Run

To run the project, simply execute:

```bash
docker-compose up --build
```

Then open your browser to `http://localhost:8000`.

## Disclaimer

This project was built with the aid of Google Gemini AI.
