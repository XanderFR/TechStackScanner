# TechStackScanner

A web application designed to help job-seekers quickly identify technologies in job descriptions, generate customized career roadmaps, and find curated learning resources. The app provides an interactive platform for discovering and learning technologies in demand by combining deterministic pattern matching with generative AI models.

**Original idea and design:** Alexander Dave Flores Respicio  
**Code assistance:** ChatGPT and Gemini

## Key Features
- **Technology Extraction:** Automatically scans job descriptions to detect programming languages, frameworks, libraries, and tools.  
- **Curated Learning Links:** Provides Google, Wikipedia, YouTube, Udemy, Coursera, and edX links for each detected technology.  
- **Interactive YouTube Search:** Fast search for full-length courses related to the technology using keyword filters and current-year optimization.
- **AI Career Roadmapping:** Uses LLMs to generate a customized 4-phase learning plan (Foundations, Core Frameworks, Portfolio Projects, and Interview Prep) based on the specific job requirements.
- **Multi-Provider LLM Integration:** Connects seamlessly to both cloud-based models (Google Gemini) and local, privacy-focused offline models (Ollama running Qwen 2.5) via LangChain.
- **Automated PDF Export:** Programmatically compiles generated AI Markdown roadmaps into styled, multi-page `.pdf` documents using ReportLab for offline study.

## Supporting Python Scripts
- `youtube_video_searcher.py`: Quickly retrieves top YouTube course videos for a given technology.  
- `youtube_course_ranking_engine.py`: Evaluates and ranks YouTube courses based on engagement, duration, popularity, recency, and content relevance.

## Purpose & Impact
This project demonstrates a practical application of web development, data parsing, automated educational content discovery, and generative AI workflow synthesis to empower learners in advancing their tech skills and breaking down complex job descriptions into actionable career steps.

## License
This project is licensed under the MIT License. See the `LICENSE` file for details.  
**Note:** This project, including its core idea and implementation, was co-created by Alexander Dave Flores Respicio with ChatGPT and Gemini as assistants. Please credit the original authors when using or adapting this project.