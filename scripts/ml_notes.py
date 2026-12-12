"""ML notebook content and article rendering; no additional build dependencies."""
import json
import re
from datetime import date
from html import escape

INTRODUCTION = (
    'A collection of expository notes, mathematical derivations, and research explorations '
    'in machine learning, probability, statistics, and theoretical computer science.'
)

# The order here defines both the contents and the sections on the page.
SUBJECTS = {
    'machine-learning-and-deep-learning-theory': (
        'Machine Learning and Deep Learning Theory',
        ('pretraining', 'optimization', 'architectures', 'model-cognition', 'training-reports'),
    ),
    'probability-and-statistics': (
        'Probability and Statistics', ('generalization', 'inference-and-sampling'),
    ),
    'theoretical-computer-science': ('Theoretical Computer Science', ()),
}

CATEGORIES = {
    'pretraining': 'Language Model Pretraining',
    'optimization': 'Optimization and Learning Dynamics',
    'architectures': 'Model Architectures and Algorithms',
    'generalization': 'Statistical Learning and Feature Learning',
    'model-cognition': 'Model Cognition and Emergent Computation',
    'inference-and-sampling': 'Sampling, Generative Models and Post-Training',
    'training-reports': 'Training Reports and Experiments',
}

# Group older categories without changing their article paths or fragment links.
ALIASES = {
    'ml-systems': 'pretraining',
    'research': 'model-cognition',
    'reinforcement-learning': 'inference-and-sampling',
}

def section_for(category):
    return ALIASES.get(category, category)

def load_entries(root):
    entries = json.loads((root / 'ml-notes/entries.json').read_text())
    paths, report_ids = set(), set()
    for entry in entries:
        assert section_for(entry['category']) in CATEGORIES or entry['category'] in SUBJECTS
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', entry['slug'])
        assert entry['title'].strip() and entry['description'].strip()
        assert date.fromisoformat(entry['updated']) >= date.fromisoformat(entry['published'])
        assert isinstance(entry['topics'], list)
        if entry['category'] == 'training-reports':
            assert re.fullmatch(r'TR-\d{3,}', entry['report_id'])
            assert entry['report_id'] not in report_ids
            report_ids.add(entry['report_id'])
        path = article_path(entry)
        assert path not in paths, f'Duplicate article: {path}'
        paths.add(path)
        assert (root / source_path(entry)).is_file(), f'Missing article body: {source_path(entry)}'
    return entries

def article_path(entry):
    return f"ml-notes/{entry['category']}/{entry['slug']}.html"

def source_path(entry):
    return f"ml-notes/_articles/{entry['category']}/{entry['slug']}.html"

def dates(entry):
    return (f'Published <time datetime="{entry["published"]}">{entry["published"]}</time>'
            f' · Updated <time datetime="{entry["updated"]}">{entry["updated"]}</time>')

def entry_links(entry, link, prefix=''):
    return ' '.join(link('[' + label + ']', url if ':' in url or url.startswith('/') else prefix + url)
                    for label, url in entry.get('links', []))

def listing(entries, category, link, level=4):
    selected = sorted((e for e in entries if section_for(e['category']) == category), key=lambda e: e['published'], reverse=True)
    if not selected:
        return ''
    items = []
    for e in selected:
        label = (e.get('report_id', '') + ' · ' if e.get('report_id') else '') + e['title']
        items.append(f'<li class="entry"><h{level}>{link(label, article_path(e))}</h{level}>'
                     f'<p class="metadata">{dates(e)}</p><p>{escape(e["description"])}</p>'
                     f'<p class="metadata">Topics: {escape(", ".join(e["topics"]))}</p>'
                     f'<p class="entry-links">{entry_links(e, link)}</p></li>')
    return '<ul class="bibliography">' + '\n'.join(items) + '</ul>'

def load_resources(root):
    groups = json.loads((root / 'ml-notes/resources.json').read_text())
    urls = set()
    def validate(group):
        assert group['title'].strip()
        assert ('resources' in group) != ('sections' in group)
        if 'sections' in group:
            assert group['sections']
            for section in group['sections']:
                validate(section)
        else:
            assert group['resources']
            for resource in group['resources']:
                assert resource['title'].strip()
                url = resource['url']
                assert url.startswith(('https://', 'http://'))
                assert url not in urls, f'Duplicate resource URL: {url}'
                urls.add(url)
    for group in groups:
        assert group['subject'] in SUBJECTS
        validate(group)
    return groups

def resource_count(group):
    if 'resources' in group:
        return len(group['resources'])
    return sum(resource_count(section) for section in group['sections'])

def resource_group(group, link, level=4):
    count = resource_count(group)
    parts = [f'<details class="resource-group"><summary><h{level}>{escape(group["title"])} '
             f'<span class="metadata">({count} {"resource" if count == 1 else "resources"})</span></h{level}></summary>']
    if 'sections' in group:
        parts.extend(resource_group(section, link, level + 1) for section in group['sections'])
    else:
        parts.append('<ul class="notebook-list">')
        for resource in group['resources']:
            attribution = (f' <span class="metadata">— {escape(resource["attribution"])}</span>'
                           if resource.get('attribution') else '')
            parts.append(f'<li>{link(resource["title"], resource["url"])}{attribution}</li>')
        parts.append('</ul>')
    parts.append('</details>')
    return '\n'.join(parts)

def landing(entries, resources, link):
    parts = ['<div class="ml-notebook"><header class="notebook-intro"><h2>Research Notes</h2>',
             f'<p>{INTRODUCTION}</p>',
             '<div role="navigation" aria-label="Research Notes sections"><ol class="references">']
    for subject, (title, _) in SUBJECTS.items():
        parts.append(f'<li>{link(title, "#" + subject)}</li>')
    parts.append('</ol></div></header>')
    topics = {
        'pretraining': 'Autoregressive objectives, scaling laws, initialization, training stability, and computational efficiency.',
        'optimization': 'How optimizer choice, curvature, and the spectrum of the Hessian shape neural network training.',
        'architectures': 'Attention mechanisms, transformer architectures, inductive biases, and efficient inference.',
        'generalization': 'High-dimensional statistical inference, generalization, and the conditions under which neural networks learn features or behave like kernel methods.',
        'model-cognition': f'In {link("Learning to Infer", "code.html#learning-to-infer")}, I study which inference algorithms transformers acquire during training and how to identify and test these computations in learned representations.',
        'inference-and-sampling': 'Sampling and inference in high dimensions, diffusion models, reinforcement learning, and language model post-training.',
        'training-reports': 'Training configurations, architectural ablations, and reproducible experiments in language model training.',
    }
    for subject, (title, subtopics) in SUBJECTS.items():
        parts.append(f'<section aria-labelledby="{subject}"><h3 id="{subject}">{escape(title)}</h3>')
        parts.append(listing(entries, subject, link))
        for slug in subtopics:
            anchors = [old for old, current in ALIASES.items() if current == slug]
            if slug == 'pretraining':
                anchors.append('technical-notes')
            parts.extend(f'<span id="{anchor}"></span>' for anchor in anchors)
            parts.append(f'<h4 id="{slug}">{escape(CATEGORIES[slug])}</h4>')
            if slug in topics:
                parts.append(f'<p>{topics[slug]}</p>')
            parts.append(listing(entries, slug, link, level=5))
        groups = [group for group in resources if group['subject'] == subject]
        if groups:
            if subject == 'machine-learning-and-deep-learning-theory':
                parts.append('<h4 id="resources">Selected Resources</h4>'
                             '<p>An evolving collection of courses, lecture notes, monographs, research papers, technical reports, and implementations on the mathematical, algorithmic, and empirical foundations of modern deep learning.</p>')
            else:
                parts.append('<h4>Selected Resources</h4>')
            parts.extend(resource_group(group, link, level=5) for group in groups)
        parts.append('</section>')
    parts.append('</div>')
    return '\n'.join(parts)

def article(entry, body, link):
    category = section_for(entry['category'])
    label = entry.get('report_id') or (SUBJECTS[category][0] if category in SUBJECTS else CATEGORIES[category])
    return (f'<article class="ml-article"><p>{link("Back to Research Notes", "../../ml-notes.html")}</p>'
            f'<header class="article-heading"><p class="metadata">{escape(label)}</p>'
            f'<h2>{escape(entry["title"])}</h2><p class="metadata">{dates(entry)}</p>'
            f'<p>{escape(entry["description"])}</p><p class="metadata">Topics: {escape(", ".join(entry["topics"]))}</p>'
            f'<p class="entry-links">{entry_links(entry, link, "../../")}</p></header>{body}</article>')

ARTICLE_SCRIPTS = '''<script src="../../ml-notes/article.js?v=20261124" defer></script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/prismjs@1.29.0/components/prism-core.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/prismjs@1.29.0/components/prism-python.min.js" defer></script>'''

def build(root, page, link, preview=False):
    entries = load_entries(root)
    page('ml-notes.html', 'Research Notes — Manuel Paez',
         INTRODUCTION, landing(entries, load_resources(root), link))
    for e in entries:
        page(article_path(e), e['title'] + ' — Manuel Paez', e['description'],
             article(e, (root / source_path(e)).read_text(), link), extra_head=ARTICLE_SCRIPTS)
    if preview:
        e = json.loads((root / 'ml-notes/_templates/entry.json').read_text())
        page('ml-notes/_preview/article.html', e['title'] + ' — Manuel Paez', e['description'],
             article(e, (root / 'ml-notes/_templates/article.html').read_text(), link),
             extra_head='<meta name="robots" content="noindex">\n' + ARTICLE_SCRIPTS)
