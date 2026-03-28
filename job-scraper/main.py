import requests
from bs4 import BeautifulSoup
import csv

URL = "https://realpython.github.io/fake-jobs/"


def get_soup(url):
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.RequestException as e:
        print(f"Request error: {e}")
        return None


def assign_category(job_title):
    title = job_title.lower()

    if "python" in title or "developer" in title or "engineer" in title:
        return "IT"
    elif "marketing" in title or "sales" in title:
        return "Marketing"
    elif "data" in title:
        return "Data"
    else:
        return "Other"


def scrape_jobs():
    soup = get_soup(URL)
    if not soup:
        return []

    all_jobs = []
    media_content = soup.find_all("div", class_="card-content")

    for count, media in enumerate(media_content, start=1):
        try:
            job_name = media.find("h2", class_="title is-5").text.strip()
            company_name = media.find("h3", class_="subtitle is-6 company").text.strip()
            location = media.find("p", class_="location").text.strip()

            time_tag = media.find("time")
            posted_time = time_tag["datetime"] if time_tag else "No time available"

            btns = media.find_all("a", class_="card-footer-item")
            apply_link = btns[1]["href"] if len(btns) > 1 else "No link available"

            description = "No description available"
            if apply_link != "No link available":
                soup1 = get_soup(apply_link)
                if soup1:
                    description_div = soup1.find("div", class_="content")
                    if description_div:
                        first_p = description_div.find("p")
                        if first_p:
                            description = first_p.text.strip()

            category = assign_category(job_name)

            single_job = {
                "Job Name": job_name,
                "Company Name": company_name,
                "Location": location,
                "Time": posted_time,
                "Apply Link": apply_link,
                "Description": description,
                "Category": category
            }

            all_jobs.append(single_job)
            print(f"Job [{count}] scraped")

        except Exception as e:
            print(f"Error scraping one job: {e}")

    print(f"\nTotal Jobs: {len(all_jobs)}")
    return all_jobs


def display_jobs(jobs):
    if not jobs:
        print("No jobs found.")
        return

    for i, job in enumerate(jobs, start=1):
        print(f"\nJob [{i}]")
        print(f"Job Name     : {job['Job Name']}")
        print(f"Company Name : {job['Company Name']}")
        print(f"Location     : {job['Location']}")
        print(f"Time         : {job['Time']}")
        print(f"Apply Link   : {job['Apply Link']}")
        print(f"Category     : {job['Category']}")
        print(f"Description  : {job['Description']}")
        print("-" * 70)


def group_jobs_by_category(jobs):
    grouped_jobs = {
        "IT": [],
        "Marketing": [],
        "Data": [],
        "Other": []
    }

    for job in jobs:
        grouped_jobs[job["Category"]].append(job)

    return grouped_jobs


def show_grouped_jobs(grouped_jobs):
    for category, jobs in grouped_jobs.items():
        print(f"\n{category} Jobs:")
        for job in jobs:
            print(f"- {job['Job Name']} | {job['Company Name']} | {job['Location']}")
        print("-" * 50)


def save_jobs_to_csv(jobs, filename="jobs.csv"):
    if not jobs:
        print("No jobs to save.")
        return

    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        fieldnames = [
            "Job Name",
            "Company Name",
            "Location",
            "Time",
            "Apply Link",
            "Description",
            "Category"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(jobs)

    print(f"Jobs saved to {filename}")


def search_jobs(jobs, keyword):
    keyword = keyword.lower().strip()
    return [job for job in jobs if keyword in job["Job Name"].lower()]


def filter_by_location(jobs, location_name):
    location_name = location_name.lower().strip()
    return [job for job in jobs if location_name in job["Location"].lower()]


def menu():
    jobs_data = []

    while True:
        print("\n--- JOB SCRAPER MENU ---")
        print("1. Scrape all jobs")
        print("2. Show all jobs")
        print("3. Group jobs by category")
        print("4. Search jobs by title")
        print("5. Filter jobs by location")
        print("6. Save jobs to CSV")
        print("0. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            jobs_data = scrape_jobs()

        elif choice == "2":
            display_jobs(jobs_data)

        elif choice == "3":
            if jobs_data:
                grouped = group_jobs_by_category(jobs_data)
                show_grouped_jobs(grouped)
            else:
                print("Please scrape jobs first.")

        elif choice == "4":
            if jobs_data:
                keyword = input("Enter keyword to search: ")
                results = search_jobs(jobs_data, keyword)
                display_jobs(results)
            else:
                print("Please scrape jobs first.")

        elif choice == "5":
            if jobs_data:
                place = input("Enter location: ")
                results = filter_by_location(jobs_data, place)
                display_jobs(results)
            else:
                print("Please scrape jobs first.")

        elif choice == "6":
            if jobs_data:
                save_jobs_to_csv(jobs_data)
            else:
                print("Please scrape jobs first.")

        elif choice == "0":
            print("Exiting program...")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    menu()