import streamlit as st
from urllib.parse import quote_plus
from datetime import datetime
import json
import re

st.set_page_config(page_title="AI JD Candidate Finder", page_icon="🔎", layout="centered")
DB = "jd_records.json"

st.markdown("""
<style>
.stApp {background:#101116;color:#f5f5f7;}
.block-container {max-width:760px;padding-top:1.4rem;padding-bottom:2rem;}
h1 {font-size:2rem!important;line-height:1.2!important;}
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {background:#202128!important;color:#fff!important;border:1px solid #393a45!important;border-radius:12px!important;}
.stButton button {background:#d6425b;color:white;border:0;border-radius:12px;height:3.2rem;font-weight:700;width:100%;}
</style>
""", unsafe_allow_html=True)

st.title("🔎 AI JD Candidate Finder")
st.caption("Enter a job title and JD. Search links are generated for Naukri, Indeed, Foundit, and GitHub.")

def load_records():
    try:
        with open(DB, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}

def save_records(data):
    try:
        with open(DB, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        st.warning("Storage may be temporary on the free hosting plan. Export your records.")

def remove_hourly_pay(text):
    patterns = [
        r'(?i)\$\s?\d+(?:\.\d+)?\s*(?:-|to)\s*\$?\s?\d+(?:\.\d+)?\s*(?:/\s*(?:hour|hr)|per\s+hour|hourly)',
        r'(?i)\$\s?\d+(?:\.\d+)?\s*(?:/\s*(?:hour|hr)|per\s+hour|hourly)',
        r'(?i)\b(?:USD\s*)?\d+(?:\.\d+)?\s*(?:-|to)\s*(?:USD\s*)?\d+(?:\.\d+)?\s*(?:dollars?\s*)?(?:/\s*(?:hour|hr)|per\s+hour|hourly)',
        r'(?i)\b(?:pay rate|hourly rate|rate per hour|compensation per hour)\s*[:=-]?\s*\$?\s*\d+(?:\.\d+)?(?:\s*(?:-|to)\s*\$?\s*\d+(?:\.\d+)?)?',
    ]
    cleaned = text
    for pattern in patterns:
        cleaned = re.sub(pattern, " ", cleaned)
    return cleaned

SKILLS = ["Python","Java","PHP","JavaScript","TypeScript","C#","C++","SQL","PostgreSQL","MySQL","MongoDB","Django","Flask","FastAPI","REST API","AWS","Azure","GCP","Docker","Kubernetes","Linux","Git","HTML","CSS","React","Angular","Node.js","Spark","Hadoop","Machine Learning","Data Engineering","Terraform","Jenkins","CI/CD","Selenium","QA","DevOps","SRE","Power BI","Tableau","Excel","Salesforce","ServiceNow","Cybersecurity","C","Go","Ruby","Swift","Kotlin"]

def extract_skills(jd):
    lower = remove_hourly_pay(jd).lower()
    found = []
    for skill in SKILLS:
        if skill.lower() in lower and skill.lower() not in [x.lower() for x in found]:
            found.append(skill)
    return found[:20]

def extract_experience(jd):
    clean = remove_hourly_pay(jd)
    patterns = [r'(?i)(\d+\s*(?:-|to)\s*\d+\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp))', r'(?i)(\d+\s*(?:-|to)\s*\d+\s*(?:years?|yrs?))', r'(?i)(\d+\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp))', r'(?i)(\d+\+?\s*(?:years?|yrs?))']
    for pattern in patterns:
        m = re.search(pattern, clean)
        if m:
            return re.sub(r'(?i)\s*(?:of\s*)?(?:experience|exp)$', '', m.group(1)).strip()
    return "Not specified"

def extract_location(jd):
    clean = remove_hourly_pay(jd)
    lines = [x.strip(" •\t") for x in clean.splitlines() if x.strip()]
    for line in lines:
        m = re.match(r'(?i)\s*(?:location|work location|job location|based in)\s*[:=-]\s*(.+)', line)
        if m:
            return m.group(1).strip()[:120]
    for phrase in ["Remote", "Hybrid", "On-site", "Onsite"]:
        if re.search(r'(?i)\b' + re.escape(phrase) + r'\b', clean):
            return phrase
    return "Not specified"

def google_search_url(query):
    return "https://www.google.com/search?q=" + quote_plus(query)

def build_search_links(title, skills, experience, location):
    # Compensation/hourly pay is deliberately excluded from every search.
    skill_terms = " ".join(f'"{s}"' for s in skills[:8])
    base = f'"{title}" {skill_terms}'.strip()
    if experience != "Not specified":
        base += f' "{experience}"'
    if location != "Not specified":
        base += f' "{location}"'
    links = {
        "Naukri": google_search_url(f"site:naukri.com {base}"),
        "Indeed": google_search_url(f"site:indeed.com {base}"),
        "Foundit": google_search_url(f"site:foundit.in {base}"),
        "GitHub — USA-oriented profile search (first)": google_search_url(f'site:github.com {base} ("United States" OR USA OR US) candidate developer'),
        "GitHub — worldwide profile search": google_search_url(f"site:github.com {base} developer candidate resume"),
        "GitHub — public resume/PDF search": google_search_url(f"site:github.com {base} (resume OR CV) (pdf OR .pdf)"),
    }
    return links

records = load_records()
job_title = st.text_input("Job Title", placeholder="e.g. Senior Python Developer")
job_description = st.text_area("Job Description", placeholder="Paste the complete JD here…", height=260)

if st.button("✨ Find Candidates", type="primary", use_container_width=True):
    if not job_title.strip() or not job_description.strip():
        st.error("Please enter both the Job Title and Job Description.")
    else:
        cleaned_jd = remove_hourly_pay(job_description)
        skills = extract_skills(job_description)
        experience = extract_experience(job_description)
        location = extract_location(job_description)
        rid = datetime.now().strftime("%Y%m%d-%H%M%S")
        record = {
            "id": rid,
            "folder_name": job_title.strip(),
            "job_title": job_title.strip(),
            "job_description": cleaned_jd.strip(),
            "required_skills": skills,
            "experience": experience,
            "location": location,
            "hourly_rate": "IGNORED",
            "created_at": datetime.now().isoformat(timespec="minutes"),
            "search_links": build_search_links(job_title.strip(), skills, experience, location),
            "candidate_sourcing_order": ["GitHub USA-oriented profile search", "GitHub worldwide profile search", "GitHub public resume/PDF search", "Naukri", "Indeed", "Foundit"]
        }
        records[rid] = record
        save_records(records)
        st.success("JD folder/record created. Hourly pay rate was ignored.")
        st.subheader("Extracted criteria")
        st.write("**Required skills:**", ", ".join(skills) if skills else "No recognized skills found")
        st.write("**Experience:**", experience)
        st.write("**JD location:**", location)
        st.caption("Hourly rate/pay per hour is excluded from criteria and search queries.")
        st.subheader("Candidate sourcing links")
        st.info("GitHub USA-oriented profile search is listed first. GitHub location is not proof of U.S. citizenship; citizenship should only be assessed when lawful and explicitly disclosed.")
        for source, url in record["search_links"].items():
            st.markdown(f"- [{source}]({url})")
        st.download_button("Export this JD folder (JSON)", json.dumps(record, ensure_ascii=False, indent=2), file_name=f"{rid}_jd_folder.json", mime="application/json")

st.divider()
st.subheader("📁 Saved JD folders")
if not records:
    st.caption("Your saved JD folders will appear here after the first search.")
else:
    for rid, record in sorted(records.items(), reverse=True):
        label = f"{record.get('job_title', record.get('folder_name', 'JD'))} · {record.get('created_at', '')}"
        with st.expander(label):
            st.write("**Skills:**", ", ".join(record.get("required_skills", [])) or "None recognized")
            st.write("**Experience:**", record.get("experience", "Not specified"))
            st.write("**Location:**", record.get("location", "Not specified"))
            for source, url in record.get("search_links", {}).items():
                st.markdown(f"- [{source}]({url})")
            st.download_button("Export folder", json.dumps(record, ensure_ascii=False, indent=2), file_name=f"{rid}.json", mime="application/json", key=f"export_{rid}")
    st.download_button("Export all folders", json.dumps(records, ensure_ascii=False, indent=2), file_name="all_jd_folders.json", mime="application/json")

st.caption("Prototype: this version generates search links and stores one JD record per search. It does not automatically scrape or download candidate resumes from third-party websites. Review results and collect only information you are authorized to use.")

