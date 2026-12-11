from flask import Flask, request, render_template_string
from urllib.parse import quote_plus
import re, os

app = Flask(__name__)
HTML = """
<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>JD Candidate Matcher AI</title>
<style>
body{font-family:system-ui;background:#10121a;color:#f5f6fb;margin:0;padding:18px}.wrap{max-width:850px;margin:auto}
.hero{padding:22px;border-radius:18px;background:linear-gradient(135deg,#30206b,#173b63);margin-bottom:18px}
.card{background:#1b1e2a;border:1px solid #34384a;border-radius:16px;padding:18px;margin-bottom:16px}
label{display:block;font-weight:650;margin:12px 0 6px}input,textarea{width:100%;box-sizing:border-box;background:#11141d;color:white;border:1px solid #42475a;border-radius:10px;padding:12px;font:inherit}
textarea{min-height:150px}button{background:#8b5cf6;color:white;border:0;border-radius:10px;padding:13px;font-weight:700;font:inherit;margin-top:14px;width:100%}
a{color:#a5c8ff;overflow-wrap:anywhere}.tag{display:inline-block;background:#30364b;padding:5px 9px;border-radius:20px;margin:4px;font-size:13px}
.result{border-top:1px solid #3a3e50;padding:12px 0}.small{font-size:13px;color:#aeb6ca}
</style></head><body><div class="wrap">
<div class="hero"><h1>JD Candidate Matcher AI</h1><p>Prototype • Search links + keyword assistance</p></div>
<div class="card"><form method="post"><label>Job Title</label><input name="job_title" placeholder="e.g. Python Developer" value="{{job_title}}" required>
<label>Job Description</label><textarea name="jd" placeholder="Paste the job description..." required>{{jd}}</textarea>
<button>Analyze JD & Generate Search Links</button></form></div>
{% if submitted %}<div class="card"><h2>JD keywords</h2>{% for k in keywords %}<span class="tag">{{k}}</span>{% endfor %}
<p class="small">Simple keyword extraction; not AI ranking. Salary/pay terms are omitted from search phrases.</p>
<h2>Candidate search links</h2><p>Review profiles manually. This prototype does not scrape or log in to platforms.</p>
{% for site,url in links %}<div class="result"><b>{{site}}</b><br><a href="{{url}}" target="_blank" rel="noopener">Open search in browser</a></div>{% endfor %}</div>{% endif %}
<div class="small">Demo only. Follow platform terms and candidate privacy rules.</div></div></body></html>
"""
STOP = set("a an the and or but for to of in on at with from by as is are be this that will have has should must years year experience skills skill job role candidate candidates required preferred responsibilities requirements salary pay hourly rate compensation".split())
def keywords(title, jd):
    words=re.findall(r"[a-z][a-z0-9+#.]{1,}", re.sub(r"[^a-z0-9+#. ]"," ",(title+" "+jd).lower()))
    freq={}
    for w in words:
        w=w.strip(".")
        if w not in STOP and len(w)>1: freq[w]=freq.get(w,0)+1
    return sorted(freq,key=lambda x:(-freq[x],x))[:12]
@app.route("/",methods=["GET","POST"])
def home():
    title=jd=""; kws=[]; links=[]; submitted=False
    if request.method=="POST":
        title=request.form.get("job_title","").strip(); jd=request.form.get("jd","").strip()
        submitted=bool(title and jd)
        if submitted:
            kws=keywords(title,jd); phrase=" ".join([title]+kws[:8])
            links=[
              ("Naukri","https://www.google.com/search?q="+quote_plus("site:naukri.com "+phrase+" candidate resume")),
              ("Indeed","https://www.google.com/search?q="+quote_plus("site:indeed.com "+phrase+" resume candidate")),
              ("Foundit","https://www.google.com/search?q="+quote_plus("site:foundit.in "+phrase+" resume candidate"))]
    return render_template_string(HTML,job_title=title,jd=jd,keywords=kws,links=links,submitted=submitted)
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
