from pathlib import Path
import json, html, os, re
from editorial import load_articles, render_article
from guides import load_guides, render_guide, guide_cards
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'dist'
BASE='https://gradetargetcalc.com'
CONFIG=json.loads((ROOT/'site-config.json').read_text())
CONTACT=(os.environ.get('CONTACT_EMAIL') or CONFIG.get('contact_email','')).strip()
PUBLIC=os.environ.get('PUBLIC_RELEASE','')=='1'
# GA4: replace the placeholder in site-config.json (ga4_measurement_id) with the real
# Measurement ID (G-XXXXXXXXXX) once the GA4 property is created. The placeholder and
# any invalid ID are ignored, so no analytics code ships until a real ID is set.
GA4_ID=(os.environ.get('GA4_MEASUREMENT_ID') or CONFIG.get('ga4_measurement_id','')).strip()
GA4_ENABLED=bool(re.fullmatch(r'G-[A-Z0-9]{6,}',GA4_ID)) and 'XXXX' not in GA4_ID
GA4_SNIPPET=(f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>'
             f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}'
             f"gtag('js',new Date());gtag('config','{GA4_ID}');</script>") if GA4_ENABLED else ''
if PUBLIC and not CONTACT: raise SystemExit('Release blocked: an owner-approved public contact email is required.')
if PUBLIC and not CONFIG.get('public_launch_approved'): raise SystemExit('Release blocked: public launch approval is required.')
def esc(s):return html.escape(str(s),quote=True)
tools=[
('final-grade-calculator','Final Grade Calculator','Calculate the final exam score you need for your target course grade using your current grade and exam weight. Compare what-if outcomes.','01','final'),
('weighted-grade-calculator','Weighted Grade Calculator','Calculate a weighted grade from assessment scores and syllabus weights. Use percentage weights for coursework or relative credits for modules.','02','weighted'),
('gpa-calculator','GPA & Semester Calculator','Calculate your semester GPA from course credits and grade points. Choose your institution’s GPA scale and see how each course contributes.','03','gpa'),
('cumulative-gpa-calculator','Cumulative GPA Calculator','Estimate your cumulative GPA after a new semester. Enter your previous GPA, new semester GPA and credits to calculate the combined average.','04','cumulative'),
('grade-percentage-calculator','Grade Percentage Calculator','Convert points earned out of total points into a percentage grade. Enter your marks to see the result and the calculation behind it.','05','percentage'),
('test-score-calculator','Test Score Calculator','Calculate your test score percentage from total questions and incorrect answers. See the number correct and the resulting percentage.','06','test'),
('grade-average-calculator','Grade Average Calculator','Find your average grade across equally weighted assignments or tests. Enter your percentages to see the mean, highest and lowest grades.','07','average')]
extras=json.loads((ROOT/'scripts/extra-tools.json').read_text())
extra_lookup={x['key']:x for x in extras}
categories={'final':'grades','weighted':'grades','average':'grades','gpa':'gpa','cumulative':'gpa','percentage':'scores','test':'scores'}
for i,x in enumerate(extras,8):
    tools.append((x['slug'],x['title'],x['description'],str(i).zfill(2),x['key']))
    categories[x['key']]=x['category']
assert len(tools)==30
lookup={x[4]:x for x in tools}
guides=load_guides()
urls=[]
MODIFIED_FILE=ROOT/'docs/url-modified.json'
MODIFIED=json.loads(MODIFIED_FILE.read_text()) if MODIFIED_FILE.exists() else {}
RELEASE_DATE='2026-11-04'
SEO_UPDATED = {
    '', 'final-grade-calculator', 'weighted-grade-calculator', 'gpa-calculator',
    'cumulative-gpa-calculator', 'grade-percentage-calculator',
    'test-score-calculator', 'grade-average-calculator',
}
CTR_UPDATED = {
    'grade-percentage-calculator',
    'exam-time-allocation-calculator', 'reading-speed-calculator',
    'must-pass-final-calculator', 'test-score-calculator',
    'points-needed-calculator', 'attendance-percentage-calculator',
    'guides/calculate-grades-within-weighted-categories',
}
SEO_UPDATE_DATE = '2026-11-14'
# Pages materially changed after release: keep sitemap lastmod honest.
CONTENT_UPDATED = {
    'about': '2026-12-29', 'privacy-policy': '2026-12-23',
    'contact': '2026-12-29', 'methodology': '2026-12-29', 'terms': '2026-12-24',
    'guides/weighted-vs-points-grades': '2026-12-25',
    'guides/what-grade-do-i-need-to-pass': '2026-12-25',
    'guides/gpa-scales-us-uk-canada': '2026-12-24',
    'final-grade-calculator': '2026-12-24',
    'weighted-grade-calculator': '2026-12-24',
    'gpa-calculator': '2026-12-24',
    'exam-time-allocation-calculator': '2026-12-24',
    'reading-speed-calculator': '2026-12-24',
    'must-pass-final-calculator': '2026-12-24',
    'test-score-calculator': '2026-12-24',
    'points-needed-calculator': '2026-12-24',
    'attendance-percentage-calculator': '2026-12-24',
    'guides/uk-module-and-year-weighted-averages': '2026-12-24',
    'guides/rounded-gpa-target-planning': '2026-12-24',
    'guides/negative-marking-penalties-and-blanks': '2026-12-24',
    'guides/failing-course-gpa-impact': '2026-12-24',
    'guides/combine-assignment-scores-different-point-totals': '2026-12-24',
    'guides/dropped-grade-policy-points-vs-percentages': '2026-12-24',
    'guides/percentage-vs-percentile-rank': '2026-12-24',
    'guides/measure-reading-speed-with-comprehension': '2026-12-24',
    'guides/rubric-feedback-to-course-grade': '2026-12-24',
    'guides/exam-pacing-optional-questions': '2026-12-24',
    'guides/seven-day-final-exam-study-plan': '2026-12-24',
    'guides/retake-gpa-transcript-checklist': '2026-12-24',
    'guides/why-gradebook-grade-changes-ungraded-work': '2026-12-24',
    'guides/attendance-target-with-classes-remaining': '2026-12-24',
    'guides/calculate-grades-within-weighted-categories': '2026-12-24',
    'guides/extra-credit-points-vs-weighted-grades': '2026-12-24',
    'guides/percentage-points-vs-percent-change-in-grades': '2026-12-24',
    'guides/how-to-raise-your-gpa-next-semester': '2026-12-25',
    'guides/first-week-semester-grade-plan': '2026-12-29',
    'guides': '2026-12-29',
    '': '2026-12-25',
    'guides/gpa-scales-us-uk-canada': '2026-12-25',
    'remaining-grade-calculator': '2026-12-25',
    'assignment-average-target-calculator': '2026-12-25',
    'grade-improvement-calculator': '2026-12-25',
    'drop-lowest-grade-calculator': '2026-12-25',
    'must-pass-final-calculator': '2026-12-25',
    'two-part-final-calculator': '2026-12-25',
    'final-counts-as-test-calculator': '2026-12-25',
    'negative-marking-calculator': '2026-12-25',
    'minimum-correct-answers-calculator': '2026-12-25',
    'rubric-grade-calculator': '2026-12-25',
    'grade-statistics-calculator': '2026-12-25',
    'class-percentile-rank-calculator': '2026-12-25',
    'attendance-target-calculator': '2026-12-25',
    'target-gpa-calculator': '2026-12-25',
    'credits-to-raise-gpa-calculator': '2026-12-25',
    'retake-gpa-calculator': '2026-12-25',
    'custom-weighted-gpa-calculator': '2026-12-25',
    'study-time-planner': '2026-12-25',
    'reading-time-calculator': '2026-12-25',
    # 2026-12-29 tool-choice sections + editor bylines on all tool pages
    'final-grade-calculator': '2026-12-29',
    'weighted-grade-calculator': '2026-12-29',
    'gpa-calculator': '2026-12-29',
    'cumulative-gpa-calculator': '2026-12-29',
    'grade-percentage-calculator': '2026-12-29',
    'test-score-calculator': '2026-12-29',
    'grade-average-calculator': '2026-12-29',
    'remaining-grade-calculator': '2026-12-29',
    'points-needed-calculator': '2026-12-29',
    'assignment-average-target-calculator': '2026-12-29',
    'grade-improvement-calculator': '2026-12-29',
    'drop-lowest-grade-calculator': '2026-12-29',
    'must-pass-final-calculator': '2026-12-29',
    'two-part-final-calculator': '2026-12-29',
    'final-counts-as-test-calculator': '2026-12-29',
    'negative-marking-calculator': '2026-12-29',
    'minimum-correct-answers-calculator': '2026-12-29',
    'rubric-grade-calculator': '2026-12-29',
    'grade-statistics-calculator': '2026-12-29',
    'class-percentile-rank-calculator': '2026-12-29',
    'attendance-percentage-calculator': '2026-12-29',
    'attendance-target-calculator': '2026-12-29',
    'target-gpa-calculator': '2026-12-29',
    'credits-to-raise-gpa-calculator': '2026-12-29',
    'retake-gpa-calculator': '2026-12-29',
    'custom-weighted-gpa-calculator': '2026-12-29',
    'study-time-planner': '2026-12-29',
    'reading-time-calculator': '2026-12-29',
    'reading-speed-calculator': '2026-12-29',
    'exam-time-allocation-calculator': '2026-12-29',
}
FEATURED_TOOLS = (
    ('exam-time-allocation-calculator', 'Exam Time Calculator'),
    ('test-score-calculator', 'Test Score Calculator'),
    ('minimum-correct-answers-calculator', 'How many questions can I miss?'),
    ('assignment-average-target-calculator', 'Assignment Average Target'),
    ('drop-lowest-grade-calculator', 'Drop Lowest Grade'),
    ('grade-statistics-calculator', 'Grade Statistics'),
    ('class-percentile-rank-calculator', 'Class Percentile Rank'),
    ('retake-gpa-calculator', 'Retake GPA'),
)
PRIORITY_RELATED_TOOLS = {
    'final': ('remaining-grade-calculator', 'must-pass-final-calculator', 'two-part-final-calculator'),
    'weighted': ('grade-average-calculator', 'remaining-grade-calculator', 'grade-percentage-calculator'),
    'gpa': ('cumulative-gpa-calculator', 'target-gpa-calculator', 'retake-gpa-calculator'),
}

SEARCH_TITLES = {
    'final': 'Final Grade Calculator: Score Needed',
    'weighted': 'Weighted Grade Calculator: Course Grade',
    'gpa': 'Semester GPA Calculator by Credits',
    'exam-time': 'Exam Time Calculator: Per Question',
    'reading-speed': 'Reading Speed Calculator (WPM)',
    'must-pass': 'Must-Pass Final Calculator: Score Needed',
    'test': 'Test Score Calculator: Questions Missed',
    'points-target': 'Points Needed Calculator: How Many?',
    'attendance': 'Attendance Percentage Calculator',
}

GUIDE_SEARCH_TITLES = {
    'uk-module-and-year-weighted-averages': 'UK Weighted Averages: Module & Year',
    'rounded-gpa-target-planning': 'Rounded GPA: Why Decimals Mislead',
    'negative-marking-penalties-and-blanks': 'Negative Marking: Penalties & Blanks',
    'failing-course-gpa-impact': 'How a Failing Course Affects GPA',
    'combine-assignment-scores-different-point-totals': 'Combine Scores with Different Totals',
    'dropped-grade-policy-points-vs-percentages': 'Dropped Grades: Points vs Percentage',
    'percentage-vs-percentile-rank': 'Percentage vs Percentile Rank',
    'measure-reading-speed-with-comprehension': 'Measure Reading Speed & Comprehension',
    'rubric-feedback-to-course-grade': 'Turn Rubric Feedback into a Grade Plan',
    'exam-pacing-optional-questions': 'Exam Pacing: Choosing Questions Wisely',
    'seven-day-final-exam-study-plan': 'Seven-Day Final Exam Study Plan',
    'retake-gpa-transcript-checklist': 'Retaking a Course: GPA Checklist',
    'why-gradebook-grade-changes-ungraded-work': 'Why Gradebook Grades Change',
    'attendance-target-with-classes-remaining': 'Reach Your Attendance Target in Time?',
    'calculate-grades-within-weighted-categories': 'Calculate Grades in Weighted Categories',
    'extra-credit-points-vs-weighted-grades': 'Extra Credit: Points vs Weighted Grades',
    'percentage-points-vs-percent-change-in-grades': 'Percentage Points vs Percent Change',
    'how-much-can-a-final-change-your-grade': 'How Much Can a Final Change Your Grade?',
    'first-week-semester-grade-plan': 'First Week Semester Grade Plan Checklist',
}

SEARCH_DESCRIPTIONS = {
    'exam-time': 'Enter your exam length, total marks and review time. See minutes per mark and how much time to spend on each question.',
    'reading-speed': 'Calculate your reading speed in words per minute. Enter the number of words you read and how many minutes and seconds it took.',
    'must-pass': 'Find the final exam score that meets both your course pass mark and the minimum required on the final itself, with a worked example.',
    'remaining': 'Find the average you need across all remaining ungraded work to reach your target course grade, based on the points already earned.',
    'assignment-target': 'Find the average you need on future assignments to reach your target grade when every assignment counts equally, with a worked example.',
    'improvement': 'Estimate your new course grade if one assessment mark is replaced, using the assessment weight and your current overall grade.',
    'drop-lowest': 'See your average after dropping your lowest scores. Enter equally weighted grades and choose how many lowest results to remove.',
    'two-part': 'Calculate the score you need on the second part of a two-part final exam from your current grade, target grade and Part 1 result.',
    'test-category': 'Plan a final exam that counts as extra tests in your test category. Find the score needed to reach your target course grade.',
    'negative-marking': 'Calculate raw exam marks with a penalty for wrong answers. Enter correct, incorrect and unanswered questions to see your total.',
    'minimum-correct': 'Find the minimum number of correct answers you need for a target test percentage, assuming every question is worth the same.',
    'rubric': 'Combine rubric criteria with different mark totals and percentage weights to calculate an overall assignment grade, step by step.',
    'statistics': 'Summarize a set of percentage grades with the mean, median, range, spread and population standard deviation in one calculation.',
    'percentile': 'Estimate your percentile rank in a class from how many students scored below, above and tied with you, using the midrank method.',
    'attendance-target': 'Find how many future classes in a row you must attend to reach your attendance target, based on classes attended and held so far.',
    'target-gpa': 'Calculate the GPA you need next semester to reach your cumulative GPA target, using your current GPA and completed credits.',
    'gpa-credits': 'Estimate how many more credits you need at a planned future GPA to reach your cumulative GPA target, and check if it is realistic.',
    'retake-gpa': 'Compare how retaking a course affects your GPA under grade-replacement rules versus counting both attempts, before you re-enrol.',
    'weighted-gpa': 'Calculate a credit-weighted GPA with your own course bonuses for honours or advanced classes, using your school’s eligible bonus rules.',
    'study-time': 'Turn your topic list into a daily study plan. Spread first-pass study and review time evenly across the days you have available.',
    'reading-time': 'Estimate how long your reading will take from the page count, typical words per page and your own measured reading speed.',
    'test': 'Enter total questions and how many you missed. See your percentage grade and number correct for an equally weighted test.',
    'points-target': 'Find how many points you still need to reach your target grade in a points-based course, and see whether the target is reachable.',
    'attendance': 'Enter classes attended and total classes held to calculate your attendance percentage. See the formula and a worked example.',
}

# Near-duplicate tools are a low-value-content risk: each page must say plainly
# when this tool is the right one and when a neighbouring tool fits better.
TOOL_CHOICE = {
 'final': ('Use this when one final exam with a known percentage weight decides whether you reach a target course grade.', [('must-pass-final-calculator','your syllabus also sets a minimum score on the final itself'),('remaining-grade-calculator','several pieces of work are still ungraded, not just one final'),('two-part-final-calculator','the final is split into two separately scored parts')]),
 'must-pass': ('Use this when you must clear two hurdles at once: the overall course pass mark and a minimum score on the final itself.', [('final-grade-calculator','there is no separate minimum on the final'),('remaining-grade-calculator','more than the final is still outstanding')]),
 'remaining': ('Use this when several assessments are still ungraded and you need the average across all of them, not a single exam score.', [('final-grade-calculator','only the final exam remains'),('points-needed-calculator','your course is graded in raw points rather than percentages'),('assignment-average-target-calculator','every remaining assignment counts equally')]),
 'two-part': ('Use this when your final exam has two parts and you already know your Part 1 score.', [('final-grade-calculator','the final is a single exam'),('must-pass-final-calculator','a minimum final score applies as well as the course target')]),
 'test-category': ('Use this when the final counts as one or more extra tests inside a weighted test category.', [('final-grade-calculator','the final has its own percentage weight in the course'),('weighted-grade-calculator','you are combining finished category averages')]),
 'points-target': ('Use this when your course grade is built from raw points earned out of points available.', [('remaining-grade-calculator','your remaining work is measured in percentages'),('grade-percentage-calculator','you only need points converted to a percentage')]),
 'assignment-target': ('Use this when every assignment counts equally and you need the average on future assignments to hit a target.', [('remaining-grade-calculator','remaining work has different weights'),('grade-average-calculator','you only need the average of grades you already have')]),
 'average': ('Use this for a simple mean of equally weighted grades you already have.', [('weighted-grade-calculator','assessments carry different syllabus weights'),('drop-lowest-grade-calculator','your lowest scores are dropped before averaging')]),
 'weighted': ('Use this when finished category averages must be combined using syllabus percentage weights.', [('grade-average-calculator','everything counts equally'),('rubric-grade-calculator','one assignment is scored against weighted rubric criteria'),('custom-weighted-gpa-calculator','you are weighting course GPA points, not assessment percentages')]),
 'rubric': ('Use this for a single assignment marked against criteria with different mark totals and weights.', [('weighted-grade-calculator','you are combining whole-course categories'),('grade-percentage-calculator','there is one score out of one total')]),
 'gpa': ('Use this for one semester: course credits and grade points in, semester GPA out.', [('cumulative-gpa-calculator','you are combining a new semester with your previous record'),('target-gpa-calculator','you know the cumulative GPA you want and need next semester\'s required GPA'),('custom-weighted-gpa-calculator','your school adds honours or advanced-course bonuses')]),
 'cumulative': ('Use this to combine a previous cumulative GPA with a new semester GPA and its credits.', [('gpa-calculator','you only need this semester\'s GPA'),('credits-to-raise-gpa-calculator','you need to know how many credits a recovery plan will take')]),
 'target-gpa': ('Use this when the cumulative target is fixed and you need the GPA required next semester.', [('credits-to-raise-gpa-calculator','the future GPA is fixed and the number of credits is the unknown'),('cumulative-gpa-calculator','you already know the new semester GPA')]),
 'gpa-credits': ('Use this when you can predict your future GPA and need to know how many credits reaching a target will take.', [('target-gpa-calculator','the credits are fixed and the required GPA is the unknown'),('retake-gpa-calculator','repeating a course is part of the plan')]),
 'retake-gpa': ('Use this to compare grade-replacement rules with counting both attempts before you re-enrol.', [('target-gpa-calculator','you are planning new courses rather than a retake'),('cumulative-gpa-calculator','you only need the combined average')]),
 'weighted-gpa': ('Use this when your school adds its own bonus points for honours or advanced courses.', [('gpa-calculator','no bonus points apply'),('weighted-grade-calculator','you are weighting assessment percentages inside one course')]),
 'attendance': ('Use this to turn classes attended and classes held into your current attendance percentage.', [('attendance-target-calculator','you need to know how many future classes you must attend to reach a target')]),
 'attendance-target': ('Use this when you have an attendance target and need the run of future classes required to reach it.', [('attendance-percentage-calculator','you only need your current percentage')]),
 'reading-speed': ('Use this to measure your own words-per-minute from a timed reading sample.', [('reading-time-calculator','you already know your speed and need the time for a set text')]),
 'reading-time': ('Use this to estimate how long a known amount of reading will take at your measured speed.', [('reading-speed-calculator','you have not measured your speed yet'),('study-time-planner','you are splitting several topics across days')]),
 'percentage': ('Use this to convert one score out of a total into a percentage grade.', [('test-score-calculator','you know total questions and how many you missed'),('points-needed-calculator','you need points still required for a target')]),
 'test': ('Use this when you know the number of questions and how many you got wrong.', [('minimum-correct-answers-calculator','you have a target percentage and need the minimum correct'),('negative-marking-calculator','wrong answers carry a penalty')]),
 'minimum-correct': ('Use this before a test to find how many correct answers a target percentage requires.', [('test-score-calculator','the test is finished and you know your misses'),('negative-marking-calculator','penalties change the raw score')]),
 'negative-marking': ('Use this when wrong answers subtract marks and blanks may be treated differently.', [('test-score-calculator','there is no penalty for wrong answers'),('class-percentile-rank-calculator','you need your rank in the class, not your raw score')]),
 'percentile': ('Use this to estimate where your score sits within the class using the midrank method.', [('grade-statistics-calculator','you need the mean, median and spread of a set of grades'),('grade-percentage-calculator','you need your own percentage, not a rank')]),
 'statistics': ('Use this to summarise a whole set of grades: mean, median, range and spread.', [('grade-average-calculator','only the simple average matters'),('class-percentile-rank-calculator','you need one student\'s rank')]),
 'drop-lowest': ('Use this when your syllabus drops a stated number of lowest equally weighted scores.', [('grade-average-calculator','no scores are dropped'),('grade-improvement-calculator','one mark is replaced rather than dropped')]),
 'improvement': ('Use this to estimate your new course grade if one assessment mark is replaced.', [('drop-lowest-grade-calculator','low scores are removed from the average'),('remaining-grade-calculator','the work is not yet graded')]),
 'exam-time': ('Use this to split exam minutes across questions by their marks, keeping checking time aside.', [('study-time-planner','you are planning revision days before the exam')]),
 'study-time': ('Use this to spread topics, first-pass study and review across the days you have.', [('exam-time-allocation-calculator','you are inside the exam and pacing questions'),('reading-time-calculator','the task is one set reading')]),
}

PRACTICAL_EXAMPLES = {
    'final': (
        'What do I need on my final to finish with 85%?',
        'If your current grade is 82% and the final is worth 25%, '
        'you need 94% on the final: 82 × 0.75 + 94 × 0.25 = 85.',
        'must-pass-final-calculator', 'Check a separate minimum exam requirement',
    ),
    'weighted': (
        'How do I calculate a grade with different weights?',
        'If coursework is 40% of the course and your exam is 60%, '
        'a coursework score of 90% and an exam score of 75% give 81% overall.',
        'guides/weighted-vs-points-grades', 'Compare weighted grades with total points',
    ),
    'gpa': (
        'How do course credits affect semester GPA?',
        'A 4.0 in a three-credit course and a 3.0 in a one-credit course '
        'give 3.75 overall: (4.0 × 3 + 3.0 × 1) ÷ 4 = 3.75.',
        'cumulative-gpa-calculator', 'Combine this semester with your previous GPA',
    ),
    'must-pass': (
        'What score do I need to pass?',
        'With 55% before a final worth 40%, you need 42.5% on the final for a 50% course grade. '
        'If your syllabus also requires at least 50% on the final, you need 50% to meet both rules.',
        'guides/what-grade-do-i-need-to-pass', 'See how course and exam pass requirements work',
    ),
    'exam-time': (
        'Try it: How much time for an 8-mark question?',
        'Enter 60 exam minutes, 10 minutes for checking, 40 total marks and 8 question marks. '
        'The 50 working minutes give 1.25 minutes per mark, so the question gets 10 minutes.',
        'guides/exam-pacing-optional-questions', 'Plan pacing for optional questions',
    ),
    'test': (
        'How many questions can I miss and still get 80%?',
        'On a 40-question test with equal marks, you need 32 correct, so you can miss 8. '
        'If a target requires a fraction of a correct answer, round up before subtracting from the total.',
        'minimum-correct-answers-calculator', 'Find the maximum you can miss for your target',
    ),
}
def link(slug,label):return f'<a href="/{slug}/">{label}</a>'
def cards(items):return ''.join(f'<a class="card" data-tool-card data-category="{categories[k]}" href="/{s}/"><span class="card-icon" aria-hidden="true">{i}</span><h3>{t}</h3><p>{d}</p><span class="arrow">Open calculator <span aria-hidden="true">↗</span></span></a>' for s,t,d,i,k in items)
def shell(slug,title,desc,body,schema=None):
    path='/' if not slug else f'/{slug}/';url=BASE+path
    schema=schema or {'@context':'https://schema.org','@type':'WebPage','name':title,'url':url,'description':desc}
    schemas=schema if isinstance(schema,list) else [schema]
    schema=schemas[0]
    if slug:schemas.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'Calculators','item':BASE+'/#calculators'},{'@type':'ListItem','position':3,'name':title.split(' | ')[0],'item':url}]})
    if slug.startswith('guides/'):
        schemas[-1]['itemListElement']=[{'@type':'ListItem','position':1,'name':'Home','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'Study guides','item':BASE+'/guides/'},{'@type':'ListItem','position':3,'name':title.split(' | ')[0],'item':url}]
    footerlinks=''.join(link(s,t) for s,t in [('about','About'),('contact','Contact'),('privacy-policy','Privacy'),('terms','Terms'),('methodology','Methodology')])
    if CONTACT: footerlinks+=f'<a href="mailto:{esc(CONTACT)}">{esc(CONTACT)}</a>'
    draft='' if PUBLIC else '<div class="status">Preview edition · Public launch is pending approval and hosting setup.</div>'
    if slug:
        math_pattern = '<div class="math-pattern" aria-hidden="true"><span>∑</span><span>%</span><span>√</span><span>÷</span></div>'
        body = body.replace('class="page-hero">', 'class="page-hero">' + math_pattern, 1)
    doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="{'index,follow' if PUBLIC and slug != '404' else 'noindex,follow'}"><link rel="canonical" href="{url}"><meta name="theme-color" content="#153a30"><meta property="og:type" content="{'article' if schema.get('@type')=='Article' else 'website'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="GradeTargetCalc"><meta property="og:image" content="https://gradetargetcalc.com/assets/og-image.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://gradetargetcalc.com/assets/og-image.png"><link rel="icon" type="image/svg+xml" href="/assets/favicon.svg"><link rel="stylesheet" href="/assets/styles.css?v=2"><script type="module" src="/assets/app.js"></script><script type="application/ld+json">{json.dumps(schemas).replace('<','&lt;')}</script><script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6770586408267314" crossorigin="anonymous"></script>{GA4_SNIPPET}</head><body{" class=home-page" if not slug else ""}><a class="skip" href="#main">Skip to content</a><header class="header"><div class="wrap"><nav class="nav" aria-label="Main navigation"><a class="brand" href="/" aria-label="GradeTargetCalc home"><span class="logo" aria-hidden="true">∑</span><span>GradeTarget<span>Calc</span></span></a><div class="navlinks"><a href="/#calculators">Calculators</a>{link('guides','Study guides')}<button class="theme" type="button" aria-label="Switch to dark mode" aria-pressed="false">◐</button></div></nav></div></header>{draft}<main id="main">{body}</main><footer class="footer"><div class="wrap"><div class="footer-top"><div><a class="brand" href="/">GradeTarget<span>Calc</span></a><p>A clearer picture of your grades. Free tools for planning your next academic step.</p></div><nav class="footer-links" aria-label="Footer navigation">{footerlinks}</nav></div><div class="footer-bottom"><span>© 2026 GradeTargetCalc.com</span><span>For planning. Your institution determines your official results.</span></div></div></footer></body></html>'''
    target=OUT/slug/'index.html' if slug else OUT/'index.html';target.parent.mkdir(parents=True,exist_ok=True)
    if slug in CONTENT_UPDATED:
        MODIFIED[url] = max(MODIFIED.get(url, RELEASE_DATE), CONTENT_UPDATED[slug])
    elif slug in CTR_UPDATED:
        MODIFIED[url] = max(MODIFIED.get(url, RELEASE_DATE), '2026-11-23')
    elif slug in SEO_UPDATED:
        MODIFIED[url] = max(MODIFIED.get(url, RELEASE_DATE), SEO_UPDATE_DATE)
    elif not target.exists() or target.read_text() != doc:
        MODIFIED.setdefault(url, RELEASE_DATE)
    target.write_text(doc)
    if slug!='404':urls.append(url)
def field(label,name,value='',unit='',min=0,max=100,help='',step='any'):
    return f'<label class="field">{label}<span class="input-wrap"><input {"class=with-unit" if unit else ""} type="number" name="{name}" value="{value}" min="{min}" max="{max}" step="{step}" required>{f"<b aria-hidden=true>{unit}</b>" if unit else ""}</span>{f"<small>{help}</small>" if help else ""}</label>'
def select(label,name,options):return f'<label class="field">{label}<select name="{name}">'+''.join(f'<option value="{v}">{t}</option>' for v,t in options)+'</select></label>'
def calculator(kind,home=False):
    title=lookup[kind][1];fields='';note='';extra=''
    if kind=='final':
        fields=select('Calculation','mode',[('needed','Score needed on final'),('overall','Overall grade after final')])+field('Current grade (%)','current',85,'%')+field('Target course grade (%)','target',88 if home else 90,'%')+field('Final exam weight (%)','weight',30,'%',0.01,100)
        note='Current grade must exclude the final and represent all other work. This tool assumes a standalone final exam.'
    elif kind=='weighted':
        fields=select('Weight system','weightMode',[('percent','Assessment weights (%)'),('credits','Module credits / relative weights')])
        extra='<div class="rows" data-rows="weighted"></div><div class="row-actions"><button class="button-secondary" type="button" data-add="weighted">+ Add assessment</button></div>'
        note='Enter completed work only. Percentage weights below 100 show your current average, not a completed course grade. Credit weights need not total 100.'
    elif kind=='gpa':
        fields=select('Maximum grade-point scale','scale',[('4','4.0'),('4.33','4.33'),('4.5','4.5'),('5','5.0'),('9','9.0'),('10','10.0')])
        extra='<div class="rows" data-rows="gpa"></div><div class="row-actions"><button class="button-secondary" type="button" data-add="gpa">+ Add course</button></div>'
        note='Enter numeric grade points from your institution’s scale, not percentages. Exclude courses your institution does not count toward GPA. No automatic letter-grade conversion is applied.'
    elif kind=='cumulative':
        fields=select('Maximum grade-point scale','scale',[('4','4.0'),('4.33','4.33'),('4.5','4.5'),('5','5.0'),('9','9.0'),('10','10.0')])+field('Previous cumulative GPA','oldGpa',3.2,'',0,10)+field('Previous GPA credits','oldCredits',45,'',0.000001,10000)+field('New semester GPA','newGpa',3.8,'',0,10)+field('New semester GPA credits','newCredits',15,'',0.000001,10000)
        note='Use GPA-bearing credits in the same unit system. The new semester must not already be included in your previous GPA. Both GPAs must use the same scale.'
    elif kind=='percentage':
        fields=field('Points earned','earned',42,'',0,1000000)+field('Points possible','possible',50,'',0.000001,1000000)
        note='Use this for a single points-based assessment. Earned points cannot exceed possible points in this calculator; extra-credit grading is not supported.'
    elif kind=='test':
        fields=field('Total questions','total',40,'',1,1000000,step='1')+field('Incorrect answers','wrong',6,'',0,1000000,step='1')
        note='Assumes equally weighted questions with no partial credit or negative marking. Count unanswered questions as incorrect.'
    elif kind=='average':
        fields='<label class="field full">Percentage grades<textarea name="grades" required aria-describedby="grade-help">80, 90, 85</textarea><small id="grade-help">Separate grades with commas, spaces or new lines. Each grade must be from 0 to 100.</small></label>'
        note='Use only when all grades have the same importance. For different point totals or assessment weights, use the weighted calculator instead.'
    elif kind in extra_lookup:
        spec=extra_lookup[kind];note=spec['note']
        for f in spec['fields']:
            if f.get('type')=='textarea':
                fields+=f'<label class="field full">{esc(f["label"])}<textarea name="{f["name"]}" required aria-describedby="help-{f["name"]}">{esc(f["value"])}</textarea><small id="help-{f["name"]}">{esc(f["help"])}</small></label>'
            elif f.get('type')=='select':fields+=select(f['label'],f['name'],f['options'])
            else:fields+=field(f['label'],f['name'],f['value'],min=f['min'],max=f['max'],step=f['step'])
    return f'''<section class="panel" {'id="final-calculator"' if home else ''} aria-label="{title}"><div class="panel-head"><h2>{'Final Grade Calculator' if home else 'Enter your grades'}</h2><span class="eyebrow">{'ƒ(x)' if home else 'Calculator'}</span></div><div class="calc-body"><form data-calculator="{kind}" novalidate><div class="form-grid">{fields}</div>{extra}<p class="field-note">{note}</p><div class="calc-buttons"><button class="primary" type="submit">Calculate <span aria-hidden="true">→</span></button><button class="button-secondary" type="reset">Reset</button></div><div class="result" role="status" aria-live="polite" aria-atomic="true"><span class="result-label">YOUR RESULT</span><strong>Let’s work it out.</strong><p>Example values are ready. Select Calculate to see the result.</p></div></form><p class="privacy-note">No sign-up. Grade inputs stay in this page.</p><noscript><p class="noscript">Enable JavaScript to use the calculator. You can still follow the formula and worked example below.</p></noscript></div></section>'''
content={
'final':{
'intro':'What do you need on the final? Enter your current course grade, your goal and the exam weight. Compare possible outcomes before you plan your revision.',
'steps':['Find the current grade for all work other than your final exam.','Enter the course percentage you want to achieve and the final’s percentage weight from your syllabus.','Calculate the required score. Switch modes if you already know your exam result.'],
'formula':'Required final score = (Target − Current × (1 − Weight / 100)) ÷ (Weight / 100)',
'example':'Your current grade is 85%, your target is 90%, and your final is worth 30%. The completed work contributes 85 × 0.70 = 59.5 percentage points. You need another 30.5 points: 30.5 ÷ 0.30 = 101.666…%. The displayed minimum is 101.67%. A target above 100% on the final is not reachable under an ordinary 0–100 grading rule.',
'detail':'The required score is rounded upward to two decimal places so the displayed minimum does not fall below the mathematical target. Outcome comparisons are rounded to the nearest hundredth. A result below zero means a zero score would already meet your target mathematically; it does not remove attendance or exam-pass requirements. If the final belongs inside a test category, other work is still ungraded, or your school drops scores, this simple model is not enough.',
'faq':[('Does current grade include the final?','No. Use the grade for all non-final work, normalized to a percentage. A gradebook treating an ungraded final as zero is not the correct input.'),('What if I need more than 100%?','Your target is not reachable using an exam score capped at 100% under these assumptions. Check the weights and consider a lower target. Extra credit or retake policies are not modeled.'),('Can I calculate what I need to pass?','Yes. Enter your course’s actual passing percentage as the target. Separate must-pass exam requirements still apply.')]
},
'weighted':{
'intro':'When coursework, quizzes and exams count differently, a simple average can mislead. Calculate a weighted average and see how much of the course your completed work represents.',
'steps':['Choose percentage assessment weights or relative module credits.','Add one row per completed assessment or module; enter its percentage score and weight.','Calculate. For incomplete percentage weights, read the current average separately from course contribution.'],
'formula':'Weighted average = Σ(Score × Weight) ÷ Σ(Weight)',
'example':'Coursework of 80% at a 40% weight and an exam of 70% at a 60% weight give (80 × 40 + 70 × 60) ÷ 100 = 74%. If only the coursework is finished, its current average is 80%, its contribution to the full course is 32 percentage points, and 60% remains ungraded.',
'detail':'Percentage weights must total no more than 100%. The tool normalizes completed work to calculate the current average; it does not silently treat unfinished assessments as zero. In module-credit mode, 65% in a 20-credit module and 75% in a 40-credit module give 71.67%. This is a credit-weighted mark, not an official UK degree classification. Institution rules about years, reassessments, borderline marks and exclusions still apply.',
'faq':[('Do the weights need to add up to 100?','Only a complete set of percentage assessment weights should total 100%. Credit or relative weights do not need to total 100.'),('Can I use UK university module credits?','Yes, choose module credits and enter each module mark and credit value. This calculates an average only, without awarding a degree class.'),('Should I enter ungraded work as zero?','Only enter zero when a zero has actually been awarded. Leave ungraded work out and check how much weight remains.')]
},
'gpa':{
'intro':'Calculate one semester’s GPA from course grade points and credits. Use the points defined by your institution, so you are not relying on a generic percentage conversion.',
'steps':['Select your institution’s maximum GPA scale.','Enter the numeric grade points and GPA-bearing credits for each included course.','Calculate the semester GPA and check the total credits and quality points.'],
'formula':'Semester GPA = Σ(Course grade points × Course credits) ÷ Σ(GPA-bearing credits)',
'example':'A 3-credit course at 4.0 points contributes 12 quality points. A 4-credit course at 3.0 contributes 12, and a 2-credit course at 2.0 contributes 4. Total quality points are 28 across 9 credits: 28 ÷ 9 = 3.11, rounded to two decimal places.',
'detail':'This calculator covers general course GPA and semester GPA on the same page because their arithmetic is identical. Selecting a maximum scale validates your numbers; it does not convert one grading system to another. Enter the points your school assigns to each course. Transfer courses, pass/fail grades and withdrawals may be excluded, and retake rules differ. A school that truncates GPA can report a slightly different number from this rounded planning estimate.',
'faq':[('Is this a US or Canadian GPA calculator?','It uses a credit-weighted formula with numeric grade points. You can select a compatible scale, but you must use your own institution’s conversion and inclusion rules.'),('Can I turn a percentage directly into a GPA?','There is no single correct conversion for every institution. Check the receiving institution’s grading table before entering grade points.'),('How do I combine semesters?','Use the cumulative GPA calculator with your previous GPA and credits plus the new semester GPA and credits. Avoid double-counting a semester.')]
},
'cumulative':{
'intro':'Combine your previous academic record with a new term. Credits determine how strongly each GPA affects the combined result.',
'steps':['Choose the common GPA scale used for both records.','Enter your previous GPA and the GPA-bearing credits it covers.','Enter a new, separate semester GPA and its GPA-bearing credits, then calculate.'],
'formula':'Cumulative GPA = (Previous GPA × Previous credits + New GPA × New credits) ÷ (Previous credits + New credits)',
'example':'A previous 3.20 GPA across 45 credits contributes 144 quality points. A new 3.80 GPA across 15 credits contributes 57. The combined estimate is (144 + 57) ÷ 60 = 3.35. Simply averaging 3.20 and 3.80 would incorrectly give 3.50.',
'detail':'The result is an estimate if either input GPA was already rounded. For the closest match to a transcript, use full-precision quality points and institution rules. This calculator combines non-overlapping records only; it does not replace failed courses, reconcile different scales, or mix semester and quarter credits. Calculate the new term from individual courses using the semester GPA tool first if needed.',
'faq':[('Why can’t I average two GPAs directly?','Different credit totals carry different weight. A 45-credit record contributes three times as much as a 15-credit term.'),('What if my previous GPA includes this semester?','Do not enter that semester again. Use non-overlapping records or calculate from the underlying courses.'),('Does this apply grade forgiveness?','No. Retakes and grade replacement require your institution’s specific policy. Adjust the underlying record only if that policy permits it.')]
},
'percentage':{
'intro':'Convert points earned into a grade percentage. This tool shows the proportion of available marks earned without assigning a universal letter grade.',
'steps':['Enter the points you earned, including any permitted partial credit.','Enter the maximum points available for the assessment.','Calculate the percentage and compare it with your course’s grading policy.'],
'formula':'Grade percentage = Points earned ÷ Points possible × 100',
'example':'Earning 42 points out of 50 gives 42 ÷ 50 × 100 = 84%. If a second assignment earns 18 out of 20, the pooled points percentage is (42 + 18) ÷ (50 + 20) × 100 = 85.71%. Averaging the two percentages would give 87%, a different weighting.',
'detail':'Decimal points are supported for partial credit. Possible points must be positive and earned points must be between zero and the maximum. This tool does not accept extra-credit scores above the maximum. It also does not apply category weights: a percentage on one assignment is not automatically your overall course grade. Use the weighted calculator when your syllabus assigns separate category percentages.',
'faq':[('What letter grade is my percentage?','Use your school’s grading table. The same percentage can correspond to different letter grades in different systems.'),('Can I enter decimal marks?','Yes. For example, 17.5 out of 20 gives 87.5%.'),('Is this the same as percent correct?','Only if the points awarded accurately reflect your correct answers. For equal-value questions without partial credit, the test score calculator is quicker.')]
},
 'test':{
'intro':'Find your score from the number of questions you missed. Designed for tests where every question has the same value.',
'steps':['Enter the total number of questions.','Enter how many were incorrect, including unanswered questions.','Calculate the number correct and percentage score.'],
'formula':'Test percentage = (Total questions − Incorrect answers) ÷ Total questions × 100',
'example':'On a 40-question test with 6 incorrect answers, 34 answers are correct. The score is 34 ÷ 40 × 100 = 85%. Each question changes the score by 2.5 percentage points on this test.',
'detail':'Both inputs must be whole numbers. Incorrect answers cannot exceed the total. A blank answer counts as incorrect in this model. The result does not account for guessing penalties, negative marking, scaled examination scores, question weights or partial credit. For those tests, calculate awarded points first and use the grade percentage tool. Do not interpret this result as an official standardized-test score.',
'faq':[('What if questions have different point values?','Use the grade percentage calculator with the actual points earned and possible. A simple question count would weight them incorrectly.'),('How are unanswered questions handled?','Include them with incorrect answers when they receive zero credit.'),('Does this calculate SAT, AP or other scaled scores?','No. Scaled scores require the exam provider’s scoring rules and cannot be inferred from this raw percentage.')]
},
'average':{
'intro':'Calculate the arithmetic mean of percentage grades that all count equally. See the range alongside the average to understand your scores.',
'steps':['Enter percentage grades separated by commas, spaces or new lines.','Check that all the grades carry equal weight.','Calculate the average, lowest grade and highest grade.'],
'formula':'Simple grade average = Sum of all percentage grades ÷ Number of grades',
'example':'For equally weighted grades of 80%, 90% and 85%, add the scores to get 255. Divide by 3 to get an 85% average. The lowest grade is 80% and the highest is 90%. A zero must be included if it is an awarded grade, not omitted as if it were blank.',
'detail':'This tool accepts values from 0 to 100 and does not assign letter grades. An arithmetic mean is appropriate only when every entered grade has equal importance. For example, averaging 10/10 and 50/100 as percentages gives 75%, while pooling the points gives 60/110 = 54.55%. Neither method should replace your syllabus: choose the weighting system actually used for your course.',
'faq':[('Should missing work count as zero?','Only if your instructor awards it a zero under the course policy. Work that has not yet been graded is different from a recorded zero.'),('Can I average letter grades?','This tool accepts percentages only. Use institution-defined grade points and credits in the GPA calculator for GPA-bearing courses.'),('What if one exam counts more than another?','Use the weighted grade calculator and enter the correct weight for each assessment.')]
}}
for x in extras:content[x['key']]=x
# Searchable directory: every calculator stays available without JavaScript.
quick_links = [
    ('grade-percentage-calculator', 'Grade Percentage', 'Turn points earned into a percentage.', '%'),
    ('weighted-grade-calculator', 'Weighted Grades', 'Combine marks using the weights in your syllabus.', '∑'),
    ('gpa-calculator', 'Semester GPA', 'Work out your GPA from course credits and grade points.', 'x̄'),
]
quick_cards = ''.join(
    f'<a class="quick-card" href="/{slug}/">'
    f'<span><span class="quick-symbol" aria-hidden="true">{symbol}</span><strong>{title}</strong><span>{description}</span></span><span aria-hidden="true">↗</span></a>'
    for slug, title, description, symbol in quick_links
)
quick_section = f'<section class="quick-section" aria-labelledby="quick-title"><h2 id="quick-title">Find the right calculator</h2><div class="quick-grid">{quick_cards}</div></section>'

home=f'''<div class="wrap"><section class="hero"><div class="hero-copy"><div class="math-pattern" aria-hidden="true"><span>∑</span><span>%</span><span>√</span><span>÷</span></div><span class="pill">Final exam planning</span><h1>Final grade calculator<em>What score do you need?</em></h1><p class="lead">Find the final exam score you need, calculate a weighted grade or GPA, and see how each result is worked out.</p><div class="hero-actions"><a class="btn" href="#final-calculator">Set my target <span aria-hidden="true">↗</span></a><a href="#calculators">Explore all tools</a></div><div class="checks"><span>Always free</span><span>No account needed</span><span>Clear formulas</span></div></div>{calculator('final',True)}</section>{quick_section}<section class="section" id="calculators"><div class="section-title"><div><h2>Browse all 30 calculators</h2></div><p>Choose the tool that fits your question.</p></div><div class="tool-filters"><label class="field">Search 30 free tools<input type="search" id="tool-search" placeholder="Try GPA, attendance or final exam"></label><label class="field">Category<select id="tool-category"><option value="all">All tools</option><option value="grades">Grades &amp; targets</option><option value="scores">Tests &amp; scores</option><option value="gpa">GPA planning</option><option value="study">Study planning</option></select></label></div><p id="tool-count" role="status">30 tools available</p><div class="grid" id="tool-directory">{cards(tools)}</div></section></div><section class="band"><div class="wrap band-grid"><div><h3>Understand the answer</h3><p>Formulas and worked examples make every result easier to check.</p></div><div><h3>Your grades stay with you</h3><p>Calculations run in your browser. No accounts or uploaded transcripts.</p></div><div><h3>Built for real course rules</h3><p>Clear assumptions help you choose the right method for your syllabus.</p></div></div></section><div class="wrap"><section class="section"><div class="section-title"><div><span class="eyebrow">Beyond the number</span><h2>Make sense of your grades.</h2></div>{link('guides','All study guides →')}</div><div class="grid">{''.join(f'<a class="card" href="/{s}/"><span class="eyebrow">Grade guide</span><h3>{t}</h3><p>{d}</p><span class="arrow">Read the guide →</span></a>' for s,t,d in [('guides/weighted-vs-points-grades','Weighted grades vs. total points','Why two sensible calculations can produce different answers.'),('guides/what-grade-do-i-need-to-pass','What grade do I need to pass?','Turn your actual passing threshold into a practical exam target.'),('guides/gpa-scales-us-uk-canada','Grading across the US, UK & Canada','Why a universal percentage-to-GPA conversion can mislead.')])}</div></section></div>'''
featured_links = ''.join(f'<li>{link(slug, label)}</li>' for slug, label in FEATURED_TOOLS)
featured = f'<section class="section" aria-labelledby="featured-tools"><h2 id="featured-tools">Exam prep and grade planning tools</h2><ul>{featured_links}</ul><p>{link("guides/first-week-semester-grade-plan", "First week of the semester grade plan")} · {link("guides/combine-assignment-scores-different-point-totals", "Combine assignments with different point totals")} · {link("guides/percentage-vs-percentile-rank", "Compare a percentage with a percentile rank")}</p></section>'
home = home.replace(quick_section, quick_section + featured, 1)
shell('','Final Grade Calculator & GPA Tools | GradeTargetCalc','Find the final exam score you need, calculate weighted grades or estimate your semester GPA. Explore 30 free student calculators and worked examples.',home,{'@context':'https://schema.org','@type':'WebSite','name':'GradeTargetCalc','url':BASE+'/'})
articles=load_articles()
assert set(articles)==set(lookup), 'Every calculator requires one complete article'
article_counts={}
for slug,title,desc,icon,kind in tools:
    c=content[kind]
    preferred = PRIORITY_RELATED_TOOLS.get(kind, ())
    candidates = sorted(
        (item for item in tools if item[4] != kind),
        key=lambda item: (item[0] not in preferred, categories[item[4]] != categories[kind]),
    )
    # Rotate within same-category pool so every tool receives related links,
    # instead of always linking the first tools in the list.
    head = [i for i in candidates if i[0] in preferred]
    pool = [i for i in candidates if i[0] not in preferred]
    start = tools.index((slug, title, desc, icon, kind)) % max(len(pool), 1)
    rotated = pool[start:] + pool[:start]
    related = ''.join(link(item[0], item[1]) for item in (head + rotated)[:6])
    learning,count=render_article(kind,title,articles[kind],related)
    supporting=[g for g in guides if slug in g['tool_slugs']]
    if supporting:
        reading_links=''.join(link('guides/'+g['slug'],esc(g['title'])) for g in supporting)
        learning=learning.replace('</aside></div>',f'<div class="supporting-guides"><h3>Related study guides</h3>{reading_links}</div></aside></div>')
    article_counts[slug]=count
    practical = ''
    if kind in PRACTICAL_EXAMPLES:
        heading, example, destination, label = PRACTICAL_EXAMPLES[kind]
        practical = f'<section class="example"><h2>{heading}</h2><p>{example}</p><p>{link(destination, label)}</p></section>'
    if kind == 'percentage':
        grid_row = '<tr>' + '<td style="width:1.2em;height:1.2em;border:1px solid currentColor"></td>' * 10 + '</tr>'
        grid = '<table aria-label="Blank 10 by 10 grid" style="border-collapse:collapse"><tbody>' + grid_row * 10 + '</tbody></table>'
        practical += f"""
        <section class="example" id="42-out-of-50-worksheet">
          <h2>Worksheet: Show 42 out of 50 in Three Ways</h2>
          <p>A pupil scores 42 out of 50 on a practice quiz. Use the grid to explain what the score means.</p>
          <ol>
            <li>Write an equivalent fraction with a denominator of 100.</li>
            <li>Shade the squares that represent the score.</li>
            <li>Write the score as a decimal and a percentage. Explain how the grid shows both.</li>
          </ol>
          {grid}
          <details><summary>Answer key</summary>
            <p>42/50 = 84/100 = 0.84 = 84%. Shade 84 squares. Each square represents one hundredth of the grid, or 1%.</p>
          </details>
          <p>Use the calculator above with 42 points earned and 50 total points to check your answer.</p>
        </section>"""
    if kind in TOOL_CHOICE:
        use_when, alternatives = TOOL_CHOICE[kind]
        alt_links = ''.join(f'<li>Use the {link(slug_alt, slug_alt.replace('-', ' '))} if {reason}.</li>' for slug_alt, reason in alternatives)
        practical += f'<section class="example"><h2>Is this the right calculator?</h2><p>{use_when}</p><ul>{alt_links}</ul><p>Choosing the method that matches your syllabus matters more than the arithmetic: the same marks can give different answers under different rules. See our {link("methodology", "calculation methodology")} for how assumptions are stated and checked.</p></section>'
    practical += '<p class="mode-note">Edited by <a href="/about/">Tashif Hasnain</a>, owner/editor of GradeTargetCalc · Formula and examples last reviewed 29 December 2026 · <a href="/contact/">Report an error</a></p>'
    search_title = SEARCH_TITLES.get(kind, title)
    desc = SEARCH_DESCRIPTIONS.get(kind, desc)
    body=f'''<div class="wrap"><header class="page-hero"><div class="crumb"><a href="/">Home</a> / Calculators</div><h1>{title}</h1><p class="lead">{c['intro']}</p></header><div class="calculator-layout">{calculator(kind)}<aside class="panel aside"><span class="eyebrow">Quick start</span><h2>How to use this tool</h2><ol>{''.join(f'<li>{s}</li>' for s in c['steps'])}</ol><p class="mode-note">Planning estimate · Check your syllabus for official grading rules.</p><a href="#formula">See the formula ↓</a><br><a href="#visual-title">Follow a visual example ↓</a></aside></div>{practical}{learning}</div>'''
    faq_schema={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in articles[kind]['faqs']]}
    shell(slug,f'{search_title} | GradeTargetCalc',desc,body,[{'@context':'https://schema.org','@type':'WebApplication','name':title,'url':BASE+'/'+slug+'/','description':desc,'applicationCategory':'EducationalApplication','operatingSystem':'Any','browserRequirements':'Requires JavaScript','isAccessibleForFree':True,'offers':{'@type':'Offer','price':'0','priceCurrency':'USD'},'author':{'@type':'Person','name':'Tashif Hasnain','url':BASE+'/about/'}},faq_schema])
def article(slug,title,desc,content):
    if slug.startswith('guides/'):
        chunks=re.split(r'(?=<h2)',content)
        content='<div class="reading-grid">'+''.join(f'<section class="learning-box">{part}</section>' for part in chunks if part.strip())+'</div><p><a href="/guides/">Explore all 23 study guides →</a></p>'
    shell(slug,f'{title} | GradeTargetCalc',desc,f'<div class="wrap"><header class="page-hero"><div class="crumb"><a href="/">Home</a> / {link("guides","Guides") if slug.startswith("guides/") else "GradeTargetCalc"}</div><h1>{title}</h1><p class="lead">{desc}</p></header><article class="content">{content}</article></div>')
article('guides/weighted-vs-points-grades','Weighted grades vs. total points','Weighted grades vs total points: choose the calculation that matches your syllabus, with a worked example showing why the same marks differ.',f'''<h2>Start with the syllabus</h2><p>A course can use assessment categories or a pool of points. These are different weighting systems. Before combining marks, find out which one your instructor uses.</p><h2>A points-based course</h2><p>Suppose you earn 18/20 on a quiz and 70/100 on an exam. Pooling the points gives 88/120 = 73.33%. The exam matters more because more points were available. Use the {link('grade-percentage-calculator','percentage calculator')} with the combined points.</p><h2>A category-weighted course</h2><p>Now suppose quizzes are worth 40% and the exam is worth 60%. The quiz percentage is 90%, so the course grade is 90 × 0.40 + 70 × 0.60 = 78%. The same marks give a different result because the syllabus assigns different importance. Use the {link('weighted-grade-calculator','weighted grade calculator')}.</p><h2>Why averaging percentages can go wrong</h2><p>The simple average of 90% and 70% is 80%. That is correct only if both assessments have equal weight. It is neither the points-based result nor the 40/60 category result above.</p><h2>Incomplete work is not always a zero</h2><p>If only the 90% quiz category has been completed, your normalized current average is 90%. Its contribution to the full course is 36 percentage points. Treating the ungraded exam as zero would produce 36%, which answers a different question. Check whether your online gradebook includes ungraded assessments before using its current percentage.</p><h2>Categories with multiple assignments</h2><p>Calculate each category’s own average first, using the instructor’s rules. Then apply category weights to those category averages. Do not apply the entire category weight separately to each assignment. Dropped scores and extra credit can change the category average.</p><h2>Quick check before you calculate</h2><p>Ask three questions. Are marks pooled into one total? Then add earned points and possible points. Are categories weighted in the syllabus? Then calculate each category average and apply its weight. Are all assessments worth the same? Only then is a simple average of percentages correct. If your gradebook shows a different number from your calculation, the most common causes are ungraded work counted as zero, a dropped score, or extra credit added to one category only.</p><h2>Worked comparison</h2><p>With quiz marks of 18/20 and an exam mark of 70/100, pooling points gives 73.33%, a 40/60 category weighting gives 78%, and a simple average gives 80%. None of these is universally right: the syllabus decides. Recording which method your course uses, and reusing it all term, prevents the common error of mixing methods between assessments.</p><h2>A bigger worked example, both ways</h2><p>Suppose a course has two homework assignments and one exam. You score 45 out of 50 and 60 out of 75 on the homework, and 130 out of 200 on the exam. In a points-based course you simply pool everything: earned points are 45 + 60 + 130 = 235, possible points are 50 + 75 + 200 = 325, and 235 ÷ 325 = 72.31%. Notice how the exam dominates: it holds 200 of the 325 points, so a weak exam score pulls the total down far more than a weak homework score.</p><p>Now imagine the same marks in a category-weighted course where homework counts for 30% and the exam counts for 70%. First average the homework percentages: 45/50 is 90% and 60/75 is 80%, so the homework category average is 85%. The exam percentage is 130/200 = 65%. Applying the weights gives 85 × 0.30 + 65 × 0.70 = 25.5 + 45.5 = 71%. The same three scores produce 72.31% under points and 71% under categories. Neither answer is an error; they reflect different promises about what matters in the course.</p><h2>How to tell which system your course uses</h2><p>Read the assessment section of the syllabus. Phrases such as “homework 30%, midterm 30%, final 40%” signal category weighting. Phrases such as “the course is graded out of 1,000 points” signal a points pool. Your online gradebook often reveals the system too: if it shows a running total of points earned out of points possible, it is pooling points; if it shows category averages with percentage weights beside them, it is weighting categories. When both appear, ask which one determines the final grade, because gradebooks sometimes display a points total for information while the official grade uses categories.</p><h2>Common mistakes to avoid</h2><ul><li>Averaging percentages from assignments with different point totals in a points-based course. A 90% on a 10-point quiz and a 60% on a 100-point exam do not average to 75% when points are pooled; they give 69 out of 110, or 62.73%.</li><li>Applying a category weight to every assignment in that category. If homework is worth 30% in total, each homework is not worth 30%.</li><li>Mixing methods mid-term, for example pooling points in October and weighting categories in December, then wondering why the trend looks strange.</li><li>Forgetting dropped scores or extra credit, which change a category average before its weight is applied.</li></ul><h2>Which system is fairer?</h2><p>Neither is automatically fairer. Points systems make the value of each assessment visible in its point total, which is easy to follow but can hide how much one large exam dominates. Category systems let an instructor protect steady work, such as weekly homework, from being swamped by one exam, but they can make a small assignment inside a heavily weighted category surprisingly powerful. What matters for planning is not fairness in the abstract; it is knowing where your next hour of study earns the most grade. In a points course, chase the largest point pools. In a category course, chase the categories with the largest weights and the lowest current averages.</p><h2>Frequently asked questions</h2><h3>Can I convert a points course into percentages?</h3><p>Yes, but only at the end: divide total earned points by total possible points. Converting each assignment to a percentage first and then averaging them changes the answer unless every assignment has the same point total.</p><h3>Why does my gradebook percentage differ from my calculation?</h3><p>The usual causes are ungraded work counted as zero, a dropped score you did not know about, extra credit inside one category, or the gradebook using categories while you pooled points. Compare category by category to find where the difference starts.</p><h3>What should I do if the syllabus is unclear?</h3><p>Ask the instructor which method determines the final grade and whether ungraded work counts as zero in the displayed average. One short question early in the term prevents a wrong target all semester.</p><p>Next: {link('final-grade-calculator','work out the final exam score you need')} or read {link('guides/calculate-grades-within-weighted-categories','how to calculate grades within weighted categories')}.</p>''')
article('guides/what-grade-do-i-need-to-pass','What grade do I need to pass?','What grade do you need to pass? Use your real course threshold, current grade and final exam weight to set a realistic target score.',f'''<h2>Find the actual pass requirements</h2><p>Check your syllabus for the passing percentage, final exam weight and any separate requirement to pass the final itself. A calculator can solve a weighted-average target; it cannot waive a mandatory exam score or attendance rule.</p><h2>Work backward from the target</h2><p>Imagine a course where your current grade, excluding the final, is 62%. You need a 60% course grade and the final counts for 40%. Your completed work contributes 62 × 0.60 = 37.2 percentage points. The final must supply 60 − 37.2 = 22.8 points. Divide by 0.40 to get 57% on the final.</p><p>Enter these values in the {link('final-grade-calculator','final grade calculator')}. Compare targets only after checking the inputs: a gradebook that counts ungraded work as zero can make your current percentage unsuitable.</p><h2>Convert a percentage to test questions carefully</h2><p>On an equally weighted 50-question exam, 57% corresponds to 28.5 correct answers. You cannot answer half a whole question correctly in this model, so you need at least 29 correct, or 58%. This changes when partial credit or different question weights apply. The {link('test-score-calculator','test score calculator')} shows raw percentages.</p><h2>Leave room for uncertainty</h2><p>A mathematical minimum is a planning reference. Course rounding rules, a change in assessment weights or an incorrectly entered current grade can change the outcome. Plan for a score above the minimum and ask your instructor about ambiguous rules.</p><h2>If the target is out of reach</h2><h2>Plan a buffer, not just a minimum</h2><p>Suppose the calculation says you need 57% and the exam has 50 equally weighted questions. That means at least 29 correct answers. Aiming for 32 or 33 correct gives room for a misread question or a stricter marker, and it turns an abstract percentage into a concrete revision target: which topics are most likely to earn those extra marks?</p><p>A required score above 100% is not attainable on a standard exam capped at 100%. Recheck the weights, then ask about legitimate options such as reassessment or academic support. A negative required score means the weighted average already meets the target even with zero on the final, but separate course requirements still apply.</p><h2>Two more worked examples</h2><p>Example one: your current grade excluding the final is 48%, the pass mark for the course is 50%, and the final counts for 30%. Completed work contributes 48 × 0.70 = 33.6 percentage points. You still need 50 − 33.6 = 16.4 points from the final, and 16.4 ÷ 0.30 = 54.67%, so plan for at least 55% on the final. Notice that you need a final score above the pass mark itself, because your coursework sits below it.</p><p>Example two: your current grade is 75%, you need 60% overall, and the final counts for 25%. Completed work contributes 75 × 0.75 = 56.25 points, leaving only 3.75 points to find, and 3.75 ÷ 0.25 = 15%. Mathematically a very low final score still passes the weighted average. But many courses also require a minimum score on the final itself, sometimes called a must-pass or hurdle requirement. If that hurdle is 40%, then 40% — not 15% — is your real target. Always check for a separate exam requirement before relaxing.</p><h2>Check your current grade before trusting it</h2><p>The calculation is only as good as the current grade you enter. Open your gradebook and confirm three things. First, does the displayed percentage exclude the final, or does it already count the final as zero? Second, are any ungraded assignments being treated as zeros? Third, have dropped scores and extra credit been applied? If the gradebook counts ungraded work as zero, your true current grade is higher than displayed, and the required final score will look scarier than it really is. Recalculate your current grade from graded work only, using the same weighting method as your syllabus.</p><h2>Turn the target into a study plan</h2><p>Once you know the percentage, translate it into marks and topics. On a 100-mark final where you need 55%, you need 55 marks; list the topics by how many marks they usually carry and how confident you feel, then secure the high-mark, high-confidence topics first. Practise under timed conditions so the target includes speed, not just knowledge. If past papers are available, score yourself honestly and compare with the target plus a buffer of about five percentage points. That buffer absorbs a misread question, a harsh marker, or a topic that appears in an unfamiliar form.</p><h2>Common mistakes</h2><ul><li>Using the pass mark as the final-exam target without working backward from the current grade and weight.</li><li>Entering a current grade that already includes the final as zero, which double-counts the final.</li><li>Ignoring a separate must-pass requirement on the exam itself.</li><li>Planning for the exact mathematical minimum with no buffer for rounding or marking variation.</li></ul><h2>Frequently asked questions</h2><h3>What if I need more than 100% on the final?</h3><p>Then the weighted target cannot be reached on a standard exam. Recheck the weights and your current grade first. If the number is correct, ask about reassessment, grade replacement, or academic support options rather than hoping for bonus marks that may not exist.</p><h3>What if the required score is negative?</h3><p>Your completed work already meets the weighted target even with zero on the final. Still check attendance rules and any must-pass exam requirement, which can apply regardless of the average.</p><h3>Does rounding help me?</h3><p>Only if your institution's rules say so. Some round 49.5% up to 50%, others do not round at all. Plan as if no rounding will rescue you, and treat any rounding as a bonus.</p>''')
article('guides/gpa-scales-us-uk-canada','GPA scales in the US, UK & Canada','Why the same percentage does not always mean the same GPA in the US, UK and Canada, and which official scale to check before converting.',f'''<h2>The formula is portable; grading rules are not</h2><p>A credit-weighted GPA divides total quality points by GPA-bearing credits. The harder question is which points and credits belong in that calculation. Use an institution’s published rules rather than a generic conversion chart.</p><h2>United States: check points and rounding</h2><p>The University of Illinois explains quality points as grade points multiplied by course credit hours. Its official GPA is truncated to two decimal places. Our planning calculators round to two decimals, so even a correct input can differ slightly from an official transcript.</p><p><a href="https://www.registrar.illinois.edu/courses-grades/calculate-your-gpa/">Source: University of Illinois GPA method</a></p><h2>United Kingdom: a weighted mark is not a degree award</h2><p>UK module marks may be weighted by credits, and degree results may also weight years differently. Manchester describes degree classes using weighted marks and publishes separate regulations. A general module average cannot apply every classification or borderline rule.</p><p><a href="https://www.manchester.ac.uk/study/international/study-abroad-exchange/support/grading-assessment/">Source: Manchester grading and assessment</a></p><h2>Canada: use the evaluating institution’s scale</h2><p>UBC publishes percentage grades and explains that a GPA equivalent requires the evaluating body’s scale. Multiplying a percentage by 4/100 is not a universal conversion. For applications, first check whether the recipient wants the original mark or its own conversion.</p><p><a href="https://students.ok.ubc.ca/academic-success/grades-performance/">Source: UBC grades and performance</a></p><h2>What to check before calculating</h2><ul><li>The grade points assigned to each grade.</li><li>Which courses count toward GPA, including transfer, pass/fail and withdrawn courses.</li><li>Whether repeated courses replace previous attempts.</li><li>Whether credits use semester, quarter or another unit system.</li><li>Whether the institution rounds or truncates results.</li></ul><h2>Why generic conversion tables mislead</h2><p>A percentage earned under one marking culture is not the same achievement as the same percentage under another. In some systems 70% is an excellent mark; in others it is average. That is why admissions offices and employers usually ask for the original transcript and apply their own conversion, and why a calculator should accept your institution's grade points instead of guessing them from a percentage.</p><p>Use the {link('gpa-calculator','GPA and semester calculator')} with institution-defined numeric points, or the {link('weighted-grade-calculator','weighted calculator')} for percentage module averages. Planning a target for next term? Read {link('guides/how-to-raise-your-gpa-next-semester','how to raise your GPA next semester')}.</p><h2>Worked example: a US semester GPA</h2><p>Suppose a student takes three courses: an A in a 3-credit course, a B+ in a 3-credit course, and a C in a 4-credit course. Using common grade points of 4.0 for an A, 3.3 for a B+, and 2.0 for a C, quality points are 4.0 × 3 = 12, 3.3 × 3 = 9.9, and 2.0 × 4 = 8. Total quality points are 29.9 across 10 credits, so the semester GPA is 29.9 ÷ 10 = 2.99. Notice that the C hurts more than the A helps, because the C course carries more credits. Always weight by credits; a simple average of 4.0, 3.3, and 2.0 would give 3.10, which overstates the result.</p><h2>Worked example: a UK weighted module average</h2><p>Suppose a UK student has module marks of 68 in a 20-credit module, 55 in a 20-credit module, and 72 in a 40-credit module. The credit-weighted average is (68 × 20 + 55 × 20 + 72 × 40) ÷ 80 = (1,360 + 1,100 + 2,880) ÷ 80 = 5,340 ÷ 80 = 66.75. That weighted mark is useful for planning, but the final degree classification may also weight different years differently and may apply borderline rules, so 66.75 is not by itself a guaranteed degree class. Check the regulations for your programme and year of entry.</p><h2>Canada: percentages, letter grades, and 4.0 scales</h2><p>Canadian institutions variously report percentages, letter grades, a 4.0 GPA, a 4.33 GPA, or a 12-point scale, and the conversion between them is set by each institution. The same 80% can be an A- at one university and a B+ at another. When applying elsewhere, send the original transcript and let the receiving institution convert with its own scale, unless it explicitly asks you to self-report a converted GPA and tells you which scale to use.</p><h2>Applying across systems</h2><p>If you are moving between countries, keep three documents together: your transcript with original marks, the grading scale or legend printed with it, and any official conversion your institution publishes. Admissions offices trust original marks plus an official scale far more than a number produced by a generic online converter. If an application form forces a single GPA value, use the scale the form specifies and keep a note of how you converted, in case you are asked to explain it.</p><h2>Common mistakes</h2><ul><li>Multiplying a percentage by 4/100 and calling it a GPA. A 70% mark becomes 2.8 by that method, yet 70% can be a strong mark in the UK and an average one elsewhere.</li><li>Averaging grade points without weighting by credits.</li><li>Assuming plus and minus grades carry the same points everywhere; some institutions use 3.3 for a B+, others use 3.33 or do not use plus/minus at all.</li><li>Ignoring rounding or truncation rules, which can move a borderline result.</li></ul><h2>Frequently asked questions</h2><h3>Is a UK 2:1 the same as a 3.0 GPA?</h3><p>Not officially. Employers and universities may use rough equivalences for screening, but each organisation sets its own mapping. Quote your actual classification and marks, and use an equivalence only when the recipient provides one.</p><h3>Which calculator should I use?</h3><p>Use a GPA calculator when your institution assigns grade points and credits, and a weighted percentage calculator when you are averaging module marks. Entering the right inputs matters more than the tool.</p><h3>Why does my calculated GPA differ from my transcript?</h3><p>Common reasons are transfer or pass/fail courses excluded from GPA, repeated-course replacement rules, different grade points for plus/minus grades, and truncation instead of rounding. Compare course by course against the official rules.</p>''')
guide_counts={}
for g in guides:
    guide_body,guide_schema,guide_words=render_guide(g,guides,tools,BASE)
    guide_counts[g['slug']]=guide_words
    guide_title = GUIDE_SEARCH_TITLES.get(g['slug'], g['title'])
    guide_desc = g['description']
    if g['slug'] == 'calculate-grades-within-weighted-categories':
        guide_desc = 'Work out each category average first, then apply the syllabus weights. Follow a worked example using homework, quizzes and exams.'
        answer = ('<section class="example"><h2>How high does my homework average need to be?</h2>'
                  '<p>If tests are 50% of the grade and your test average is 80%, they contribute 40 points. '
                  'If quizzes are 25% and your average is 72%, they contribute 18 points. '
                  'To finish with 75%, homework must contribute 17 points. Since homework is worth 25%, '
                  'divide 17 by 0.25 to find the required homework average of 68%.</p></section>')
        guide_body = guide_body.replace('</header>', '</header>' + answer, 1)
    shell('guides/'+g['slug'],guide_title+' | GradeTargetCalc',guide_desc,guide_body,guide_schema)
legacy=[{'slug':'weighted-vs-points-grades','title':'Weighted grades vs. total points','excerpt':'Understand why different grading methods give different results.','category':'Grade calculations'},{'slug':'what-grade-do-i-need-to-pass','title':'What grade do I need to pass?','excerpt':'Check the pass threshold and separate exam requirements.','category':'Grade calculations'},{'slug':'gpa-scales-us-uk-canada','title':'GPA scales in the US, UK & Canada','excerpt':'Why a generic percentage conversion can mislead.','category':'GPA & assessment'}]
all_guides=legacy+guides
categories_guides=['Grade calculations','GPA & assessment','Study planning']
hub_nav=''.join(f'<a href="#topic-{i}">{esc(cat)}</a>' for i,cat in enumerate(categories_guides))
hub_sections=''.join(f'<section class="section" id="topic-{i}"><div class="section-title"><div><span class="eyebrow">Study guide collection</span><h2>{esc(cat)}</h2></div></div><div class="grid">{guide_cards([g for g in all_guides if g["category"]==cat])}</div></section>' for i,cat in enumerate(categories_guides))
hub=f'''<div class="wrap"><header class="page-hero"><div class="crumb"><a href="/">Home</a> / Study guides</div><span class="eyebrow">The learning library · 23 guides</span><h1>Student grade &amp; study guides</h1><p class="lead">Understand your gradebook, make sense of GPA and turn assessment targets into practical study plans.</p></header><section class="guide-hub-intro"><h2>Start with the question you need to answer.</h2><p>A number is useful only when the method fits your course. These guides work through common gradebook problems, explain which records to include and show how to check the result. Each new guide includes a numerical example, clear limitations and links to a calculator you can use next.</p><p>Choose grade calculations for points and weighting, GPA and assessment for transcript and scoring questions, or study planning for attendance, reading and exam preparation. Examples use stated assumptions rather than a universal grading policy. Your syllabus and institution determine your official outcome.</p><nav class="guide-topics" aria-label="Guide topics">{hub_nav}</nav></section>{hub_sections}</div>'''
shell('guides','Study Guides: Grades, GPA & Exam Planning | GradeTargetCalc','Explore 23 practical study guides covering weighted grades, GPA, gradebook errors, attendance, reading and exam planning, with examples and useful calculators.',hub,{'@context':'https://schema.org','@type':'CollectionPage','name':'Student grade and study guides','url':BASE+'/guides/','mainEntity':{'@type':'ItemList','numberOfItems':len(all_guides),'itemListElement':[{'@type':'ListItem','position':i,'url':BASE+'/guides/'+g['slug']+'/','name':g['title']} for i,g in enumerate(all_guides,1)]}})
(ROOT/'docs/guide-word-counts.json').write_text(json.dumps(guide_counts,indent=2)+'\n')
article('about','About GradeTargetCalc','GradeTargetCalc is owned and edited by Tashif Hasnain: free grade calculators and study guides with clear formulas, worked examples and stated limits.',f'''<h2>Who runs GradeTargetCalc</h2><p>GradeTargetCalc is owned and edited by Tashif Hasnain. It is an independent educational calculator project, created to give students clear, free tools without an account or paywall.</p><h2>Our purpose</h2><p>Students often know their marks but not what those marks mean for a target: the final score needed, the GPA a semester will produce, or whether an attendance target is still reachable. GradeTargetCalc answers those questions with a calculator, the formula behind it, a worked example you can check by hand, and the limits of the method stated on the same page.</p><h2>What makes a page ready to publish</h2><p>Every calculator page must state its inputs, show its formula, include at least one worked example with real numbers, name the assumptions that would change the answer, and point to the neighbouring tool when a different syllabus rule applies. A page that cannot meet that standard is not published. Study guides follow the same rule and cite the institutional sources behind grading methods where a method comes from a university or examination body.</p><h2>How we build the tools</h2><p>We make the assumptions visible, explain the mathematics and include worked examples. Calculations run locally in your browser. We do not request transcripts or claim access to a school’s records.</p><h2>Content and editorial process</h2><p>We use AI-assisted tools for drafting and development. Published learning guides explain the implemented formulas with reproducible examples and tool-specific limitations. Formula and input checks help us identify errors; they do not constitute review by your institution or an independent academic certification.</p><h2>Scope and independence</h2><p>We are not a university, examination board or academic advising service. We are not affiliated with the institutions cited in our guides. Estimates cannot replace an institution’s official results or regulations.</p><h2>Review and updates</h2><p>Formulas and examples are rechecked when a tool changes and during periodic site reviews; calculator pages show the date their formula and examples were last reviewed. When a correction changes a result, the page is updated rather than quietly edited, and the methodology page explains rounding and validation choices.</p><h2>Corrections</h2><p>We aim to correct errors and clarify unclear assumptions. Reports that include the calculator name, example inputs and the expected result are checked against the formula and the worked examples before any change is published. See our {link('methodology','methodology')} and {link('contact','contact page')} for reporting information.</p>''')
contact_content=f'<p>For calculation errors, accessibility issues or privacy requests, email <a href="mailto:{esc(CONTACT)}">{esc(CONTACT)}</a>.</p>' if CONTACT else '<div class="status">Preview notice: a public contact address is awaiting owner verification. This page is not ready for public launch.</div>'
article('contact','Contact us','Contact GradeTargetCalc to report a calculation error, accessibility issue or privacy request, and see what details help us investigate quickly.',contact_content+'''<h2>Reporting a calculation issue</h2><p>Include the calculator name, non-sensitive example inputs, the result you expected and the result shown. If possible, explain the formula or syllabus rule involved. For a display problem, include your device and browser name.</p><h2>What happens after you write</h2><p>Messages are read by the site owner/editor. Calculation reports are reproduced with the inputs you provide, checked against the published formula and worked example, and corrected on the page if an error is confirmed. We cannot advise on individual academic decisions, change official results, or act for your institution; for those, contact your instructor, adviser or registrar.</p><h2>Protect your privacy</h2><p>Please do not send student IDs, transcripts, passwords or other private records. We cannot access or amend official academic results. Your institution is the right contact for grading decisions.</p>''')
article('methodology','Calculation methodology','How GradeTargetCalc formulas, rounding, validation and stated assumptions work, and what our grade calculators deliberately do not model.',f'''<h2>How results are calculated</h2><p>Our tools use the formulas shown on each calculator page. Grade and score inputs normally range from 0 to 100. GPA inputs use numeric institution-defined points and the selected maximum scale. Blank, non-finite and out-of-range values are rejected.</p><h2>Precision</h2><p>Calculations use JavaScript floating-point numbers. Ordinary results display rounded to two decimal places. Required final scores round upward to two decimals to avoid understating a minimum. Official systems may use different rounding or truncation rules.</p><h2>Validation and review</h2><p>Development checks cover worked examples, boundary values, invalid inputs and the consistency of weighted averages. These checks are not independent academic certification. Contact us with a reproducible issue if a result appears incorrect.</p><h2>What is not modeled</h2><p>Some dedicated tools let you model a selected retake policy, equally weighted dropped scores or a stated must-pass threshold. These rules are never inferred from a school name. Other calculators do not apply them automatically. Curved or standardized scores, extra credit and official degree classifications are not modeled. Read the calculator-specific assumptions and your syllabus.</p><h2>How a formula gets checked</h2><p>Each calculator is tested three ways before publication: the worked example on the page is calculated by hand and compared with the tool output; boundary values such as 0%, 100% and a required score above 100% are entered to confirm the tool reports impossibility instead of inventing a reachable target; and invalid inputs such as blanks, text and out-of-range percentages are rejected with an explanation. Automated tests cover the underlying mathematics for every tool, so a later edit that breaks a formula fails the build instead of reaching readers.</p><h2>Choosing between similar calculators</h2><p>Several tools solve related problems under different syllabus rules: a single final exam, several remaining assessments, a must-pass hurdle, or a points-based course. Each calculator page states when it is the right tool and links to the neighbouring calculator when a different rule applies, because using the wrong method is a more common source of error than arithmetic.</p><h2>Sources</h2><p>Credit-weighted GPA and grading-scale explanations follow published university guidance, linked from the relevant guides and below. Where institutions differ, the page says so and does not present one school's rule as universal.</p><h2>Reference methods</h2><ul><li><a href="https://www.registrar.illinois.edu/courses-grades/calculate-your-gpa/">University of Illinois: credit-weighted GPA</a></li><li><a href="https://students.ok.ubc.ca/academic-success/grades-performance/">UBC: grading and GPA conversions</a></li><li><a href="https://www.manchester.ac.uk/study/international/study-abroad-exchange/support/grading-assessment/">Manchester: grading and assessment</a></li></ul><p>{link('contact','Report an issue')}</p>''')
article('privacy-policy','Privacy policy','How GradeTargetCalc handles calculator inputs, theme preferences, hosting data, Google AdSense advertising cookies and your privacy choices.',f'''<p>Effective date: 22 December 2026. This policy explains what information GradeTargetCalc and its service providers process when you use this site.</p><h2>Calculator inputs</h2><p>Your grades and calculator inputs are processed in your browser. This version does not send them to us, store them on a server or put them in page URLs. Inputs reset when you reload or leave the page.</p><h2>Theme preference</h2><p>If you select a light or dark theme, the site stores that preference in your browser’s local storage. You can remove it by clearing site data in your browser. Grade inputs are not saved in local storage.</p><h2>Hosting and technical information</h2><p>Your hosting provider receives information needed to deliver web pages, such as your IP address, requested URL and browser information. This site is hosted on GitHub Pages; its <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">privacy statement</a> describes its processing.</p><h2>Advertising and cookies</h2><p>GradeTargetCalc uses Google AdSense to display advertising. Google and its partners may use cookies and similar technologies to serve, measure and, where permitted, personalize ads based on your visits to this and other websites. These technologies may process information such as your IP address, device and browser information, pages visited and interactions with ads.</p><p>You can learn how Google uses information from sites that use its services in <a href="https://policies.google.com/technologies/partner-sites">Google’s partner-sites policy</a>. You can manage or opt out of personalized advertising in <a href="https://adssettings.google.com/">Google Ads Settings</a>, and control cookies through your browser settings. Where consent is required, advertising choices are presented through Google’s consent tools before personalized ads are served.</p><h2>Analytics</h2>{'<p>GradeTargetCalc uses Google Analytics 4 to understand how visitors use the site, such as which calculators and guides are viewed and how visitors arrive. Google Analytics uses cookies and similar technologies and may process information such as your IP address (used to derive approximate location), device and browser information, pages visited and interactions with the site. We use this information in aggregate to improve our tools and content; calculator inputs are not sent to Google Analytics. You can control cookies through your browser settings and learn how Google uses information from sites that use its services in <a href="https://policies.google.com/technologies/partner-sites">Google’s partner-sites policy</a>.</p>' if GA4_ENABLED else '<p>We do not currently use Google Analytics on this site. If analytics is added, this policy will be updated to describe it before or when it is enabled.</p>'}<h2>Messages and privacy requests</h2><p>If you contact us by email, the email provider processes your message and sender information. We use messages to respond and investigate issues; please avoid sensitive academic records. Email <a href="mailto:{esc(CONTACT)}">{esc(CONTACT)}</a> for privacy questions, requests about messages you have sent, or correction reports.</p><h2>Children and academic records</h2><p>The tools do not require an account, age, name or student identifier. Do not submit children’s personal information or academic records through correspondence. External websites linked from this site have their own privacy practices.</p>''')
article('terms','Terms and conditions','Terms for using GradeTargetCalc free grade calculators and study guides as planning estimates, including accuracy, availability and responsibility.',f'''<p>Effective date: 1 November 2026.</p><h2>Use of the tools</h2><p>GradeTargetCalc provides free educational calculations and explanations. You may use the tools for personal or classroom planning. Do not use the site to disrupt service or misrepresent estimates as official academic records.</p><h2>Accuracy and academic decisions</h2><p>Results depend on your inputs and the assumptions shown. We aim for accurate mathematics, but cannot guarantee that a result matches your institution’s rules. Confirm requirements with your instructor or registrar before making academic decisions.</p><h2>Availability and changes</h2><p>Tools and content may change or be unavailable. We may correct errors and update these terms. Material changes will be reflected in the effective date.</p><h2>Responsibility</h2><p>To the extent permitted by applicable law, the site is provided as available without warranties of uninterrupted operation or suitability for a particular academic outcome. Nothing in these terms excludes rights or responsibilities that cannot lawfully be excluded.</p><h2>Original content and external references</h2><p>Site branding, text and implementation belong to their respective rights holders. External references are provided for context and do not imply endorsement. Contact us through the {link('contact','contact page')} about corrections or rights concerns.</p>''')
shell('404','Page not found | GradeTargetCalc','Find a student grade calculator.', '<div class="wrap"><section class="page-hero"><span class="eyebrow">404</span><h1>Let’s get you back on track.</h1><p class="lead">This page could not be found.</p><a class="btn" href="/">Explore the calculators</a></section></div>')
(OUT/'404.html').write_text((OUT/'404/index.html').read_text());(OUT/'404/index.html').unlink();(OUT/'404').rmdir()
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc><lastmod>{MODIFIED.get(u,RELEASE_DATE)}</lastmod></url>' for u in urls)+'</urlset>')
(OUT/'ads.txt').write_text('google.com, pub-6770586408267314, DIRECT, f08c47fec0942fa0\n', encoding='utf-8')
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n')
(OUT/'CNAME').write_text('gradetargetcalc.com\n');(OUT/'.nojekyll').touch()
(OUT/'assets/favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="#2457d6"/><path d="M45 15H18l16 17-16 17h27" fill="none" stroke="white" stroke-width="5" stroke-linejoin="round"/></svg>')
print(f'Built {len(urls)} pages plus 404; public release={PUBLIC}; contact configured={bool(CONTACT)}')

(ROOT/"docs/article-word-counts.json").write_text(json.dumps(article_counts,indent=2)+"\n")

MODIFIED_FILE.write_text(json.dumps({u:MODIFIED.get(u,RELEASE_DATE) for u in urls},indent=2)+'\n')

# IndexNow ownership proof is separate from SSL and is not a content URL.
indexnow_key=CONFIG.get('indexnow_key','')
if indexnow_key:
    assert re.fullmatch('[a-f0-9]{32}',indexnow_key), 'Invalid IndexNow key'
    (OUT/(indexnow_key+'.txt')).write_text(indexnow_key,encoding='utf-8')
