
import os
import json
import requests

from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Load API keys from .env
load_dotenv()

CONTEXT_API_KEY = os.getenv("CONTEXT_DEV_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

CONTEXT_URL = "https://api.context.dev/v1/web/crawl"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


# Define the structure of each job vacancy
class JobVacancy(BaseModel):
    job_title: str
    company: str = "Not specified"
    location: str = "Not specified"
    skills: list[str] = Field(default_factory=list)
    experience: str = "Not specified"
    job_description: str = "Not specified"
    source_url: str = "Not specified"


def scrape_website(url):
    """Collect website content using Context.dev."""

    headers = {
        "Authorization": f"Bearer {CONTEXT_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "url": url,
        "maxPages": 1,
        "maxDepth": 0
    }

    response = requests.post(
        CONTEXT_URL,
        headers=headers,
        json=payload,
        timeout=120
    )

    response.raise_for_status()
    data = response.json()

    content_parts = []

    for page in data.get("results", []):
        page_text = (
            page.get("markdown")
            or page.get("content")
            or ""
        )

        if page_text:
            content_parts.append(page_text)

    if not content_parts:
        raise ValueError("No website content was returned.")

    return "\n\n".join(content_parts)


def extract_jobs(website_content, source_url):
    """Use OpenRouter AI to identify job vacancies."""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "X-Title": "Day 35 Talent Scraping Agent"
    }

    prompt = f"""
You are an IT recruitment data extraction assistant.

Read the website content below and identify actual IT job vacancies.

Extract these fields:
- job_title
- company
- location
- skills
- experience
- job_description
- source_url

Rules:
1. Do not invent job vacancies.
2. Use "Not specified" for missing text fields.
3. Use an empty list when skills are unavailable.
4. Return only valid JSON.
5. Use this JSON format:
{{
  "jobs": [
    {{
      "job_title": "Python Developer",
      "company": "Example Company",
      "location": "Hyderabad",
      "skills": ["Python", "SQL"],
      "experience": "2 years",
      "job_description": "Job details",
      "source_url": "{source_url}"
    }}
  ]
}}

Website content:
{website_content[:20000]}
"""

    payload = {
        "model": "openrouter/free",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1
    }

    response = requests.post(
        OPENROUTER_URL,
        headers=headers,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()
    ai_text = result["choices"][0]["message"]["content"]

    # Convert AI response into structured JSON
    start = ai_text.find("{")
    end = ai_text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("AI did not return valid JSON.")

    extracted_data = json.loads(ai_text[start:end + 1])

    jobs = [
        JobVacancy(**job)
        for job in extracted_data.get("jobs", [])
    ]

    return jobs


def main():
    print("\nDAY 35 - AUTONOMOUS TALENT SCRAPING AGENT")
    print("-" * 45)

    if not CONTEXT_API_KEY or not OPENROUTER_API_KEY:
        print("Error: Check your API keys in the .env file.")
        return

    website_url = input("Enter an IT job website URL: ").strip()

    if not website_url.startswith(("https://", "http://")):
        print("Please enter a valid website URL.")
        return

    try:
        print("\nStep 1: Scraping website with Context.dev...")
        website_content = scrape_website(website_url)
        print("Website content collected successfully.")

        print("\nStep 2: Extracting job vacancies with OpenRouter...")
        jobs = extract_jobs(website_content, website_url)

        output = {
            "industry": "IT / Software Development",
            "source_url": website_url,
            "total_jobs": len(jobs),
            "jobs": [
                job.model_dump() for job in jobs
            ]
        }

        with open("job_vacancies.json", "w", encoding="utf-8") as file:
            json.dump(output, file, indent=4, ensure_ascii=False)

        print(f"\nCompleted! Total jobs found: {len(jobs)}")
        print("Results saved in job_vacancies.json")

    except requests.exceptions.RequestException as error:
        print(f"API request failed: {error}")

    except (ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"Data processing error: {error}")


if __name__ == "__main__":
    main()
