"""Generate static academic pages from shared bibliography and project records."""
from pathlib import Path
from html import escape
import argparse
import ml_notes
ROOT = Path(__file__).resolve().parents[1]
PROFILE_PHOTO = 'manuelpaez_profilepic_november2025.jpg'

LINK_ICONS = {
    'CV': 'id-card', 'Google Scholar': 'google-scholar', 'GitHub': 'github',
    'LinkedIn': 'linkedin', 'X': 'x-twitter', 'Email': 'envelope',
    'Paper': 'file-lines', 'Original paper': 'file-lines', 'Report': 'file-lines',
    'arXiv': 'arxiv', 'Code': 'github', 'Slides': 'chalkboard',
    'PDF': 'book-open', 'Course': 'graduation-cap', 'Documentation': 'book-open',
    'Fork': 'code-fork', 'Release': 'tag',
}

def link(text, url, icon=None):
    extra = ' target="_blank" rel="noopener noreferrer"' if url.startswith(('https:', 'http:')) or url.endswith('.pdf') else ''
    graphic = (f'<svg class="link-icon" aria-hidden="true" focusable="false">'
               f'<use href="assets/link-icons.svg#{LINK_ICONS[icon]}"></use></svg>' if icon else '')
    return f'<a href="{escape(url, quote=True)}"{extra}>{graphic}{escape(text)}</a>'

def resource_link(label, url):
    return link(f'[{label}]', url, label)

ising_paper = ('Manuscripts in Preparation', 'Low-Dimensional ℓ₁ Embeddings of Ising Disagreement Metrics via Functional Inequalities', ['Manuel Paez','Alexandr Andoni'], 'Manuscript in preparation, 2026.', [])

papers = [
 ('Research Papers', 'Fast Geometric Spanners via Approximate Nearest Neighbor Search', ['Alexandr Andoni','Manuel Paez','Krish Singal','Tian Zhang'], 'Innovations in Theoretical Computer Science (ITCS), 2027. Accepted.', [('arXiv','https://arxiv.org/abs/2609.26934')]),
 ('Research Papers', 'Asymmetric Similarity Matching: A Normative Framework for Predictive Neural Computation', ['Xuehao Ding','Marco Zenari','Manuel Paez','Dmitri B. Chklovskii'], 'Submitted to Neural Computation, 2026.', []),
 # Preserve agreed website order until the HiLD manuscript author order is confirmed.
 ('Workshop Publications', 'Rank-One Spectral Normalization Accelerates Projected Feature Learning', ['Chryseis Xinyi Liu','Manuel Paez'], 'ICML 2026 Workshop on High-Dimensional Learning Dynamics (HiLD), 2026.', [('Paper','https://openreview.net/forum?id=ufLJLAUCO6'),('Code','https://github.com/Chryseisliu/spectral_normalization_accelerates_feature_learning')]),
 ising_paper,
 ('Manuscripts in Preparation', 'SAMI: Supervised Affinity Map Inpainting for Neuron Segmentation in Volume Electron Microscopy', ['Manuel Paez','Jingpeng Wu','Dmitrii Chklovskii'], 'Manuscript in preparation.', []),
]
# Optional slides field links only verified presentation PDFs.
projects = [
 ('Upper Bound Energy Barriers for Simulated Annealing in Spherical Spin Glasses', 'Manuel Paez · IEOR 8100: Log-Concave Probability · Spring 2026 · Course report', 'IEOR8100_Upper_Bound_Energy_Barriers_Spherical_Spin_Glasses_Paez_2026.pdf', None, 'projects/IEOR8100_Energy_Simulated_Annealing_Pure_Spherical_Spin_Slides_Paez_2026.pdf'),
 ('Provably Learning the Softmax Kernel of an Attention Head via the Method of Moments', 'CS 6998: Theoretical Foundations of LLMs · Course report', 'COMS6998_TheoreticalFoundationsLLMs_manuelpaez_finalproject.pdf', 'https://www.cs.columbia.edu/~djhsu/coms6998-s25/', None),
 ('Survey and Extensions for Sketching Algorithms for Earth-Mover Distance and Chamfer Distance', 'Algorithms for Massive Data · Course report', 'COMSE9886_Algorithms_for_Massive_Data_PaezGuoMckelvie.pdf', 'https://www.cs.columbia.edu/~andoni/algoF23/index.html', None),
 ('Uncovering User Information from Obfuscated K-Clustering', 'Unsupervised Learning · Course report', 'COMSW4774_ClusterPackage_ColemanEyrePaez.pdf', None, None),
 ('Spectral Sparsification', 'Advanced Algorithms · Course report', 'COMS4232_Advanced_Algorithms_finalproject_paezcunninghamnatan.pdf', None, None),
 ('Knowledge Distillation for Efficient Tiny Masked Autoencoders for Medical Imaging', 'CS 6998: Advanced Topics in Deep Learning · Course report', 'COMS6998_AdvancedTopicDL_projectreport_paezdassumlibrandi.pdf', 'https://www.advtopicsindeeplearning.com/', None)
]
notes = [
 ('Inductive Biases and Variable Creation in Self-Attention Mechanisms', 'Theoretical Foundations of LLMs · Scribed lecture notes', 'COMS6998_TheoreticalFoundationsLLMs_Edelmanscribe_paezdevaul.pdf', 'https://www.cs.columbia.edu/~djhsu/coms6998-s25/', None),
 ('Streaming for Graphs: Distance and Triangle Counting', 'Algorithms for Massive Data · Scribed lecture notes', 'COMSE6998_Algorithms_for_Massive_Data_Scribe_Lecture_2_manuelpaez.pdf', 'https://www.cs.columbia.edu/~andoni/algoF23/index.html', None),
 ('Sparse Fourier Transform', 'Algorithms for Massive Data · Scribed lecture notes', 'COMSE6998_Algorithms_for_Massive_Data_Scribe_Lecture_12_manuelpaez.pdf', 'https://www.cs.columbia.edu/~andoni/algoF23/index.html', None)
]

def paper(p):
    _, title, authors, status, links = p
    names = ', '.join('<strong>Manuel Paez</strong>' if a == 'Manuel Paez' else escape(a) for a in authors)
    status_html = escape(status)
    for venue in ['Innovations in Theoretical Computer Science (ITCS)', 'Neural Computation', 'ICML 2026 Workshop on High-Dimensional Learning Dynamics (HiLD)']:
        status_html = status_html.replace(escape(venue), '<em>'+escape(venue)+'</em>')
    return f'<li class="entry"><h3>{escape(title)}</h3><p class="authors">{names}</p><p class="metadata">{status_html}</p><p class="entry-links">'+ ' '.join(resource_link(label,url) for label,url in links)+'</p></li>'

def project(p):
    title, meta, pdf, course, slides = p
    links = resource_link('Report' if 'Course report' in meta else 'PDF', 'projects/'+pdf)
    if course: links += ' ' + resource_link('Course',course)
    if slides: links += ' ' + resource_link('Slides',slides)
    return f'<li class="entry"><h3>{escape(title)}</h3><p class="metadata">{escape(meta)}</p><p class="entry-links">{links}</p></li>'

def listing(items, renderer): return '<ul class="bibliography">'+ '\n'.join(renderer(p) for p in items)+'</ul>'

def page(filename, title, description, body, home=False, redirect=None, extra_head=""):
    prefix = "../" * (len(Path(filename).parts) - 1)
    active = "ml-notes.html" if filename.startswith("ml-notes/") else filename
    nav = ' '.join(f'<a href="{prefix}{url}"'+(' aria-current="page"' if active==url else '')+f'>{name}</a>' for name,url in [('Home','index.html'),('Publications','publications.html'),('Academic Projects','projects.html'),('Code','code.html'),('Research Notes','ml-notes.html'),('CV','manuelpaez_curriculum_vitae.pdf')])
    canonical = 'https://manuelpaeza.github.io/' + ('' if home else filename)
    if home:
        image = canonical + PROFILE_PHOTO
        extra_head = f'''<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(description)}">
<meta name="twitter:image" content="{image}">
{extra_head}'''.rstrip()
    refresh = f'<meta http-equiv="refresh" content="0; url={redirect}">' if redirect else ''
    result=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{canonical}">
<link rel="icon" type="image/svg+xml" sizes="any" href="{prefix}assets/favicon.svg">
<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(description, quote=True)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<link rel="preload" href="{prefix}assets/fonts/IBMPlexSans-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{prefix}assets/fonts/IBMPlexSans-Light.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}styles.css?v=20261211">
{refresh}
{extra_head}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<div class="site-shell">
<header class="site-header"><h1><a href="{prefix}index.html">Manuel Paez</a></h1><nav aria-label="Main navigation">{nav}</nav></header>
<main id="main" class="{'home-grid' if home else ('page-content projects-page' if filename == 'projects.html' else 'page-content')}">
{body}
</main>
</div>
</body>
</html>
'''
    (ROOT/filename).parent.mkdir(parents=True, exist_ok=True)
    (ROOT/filename).write_text(result)

def learning_to_infer(heading_tag):
    return f'''<{heading_tag}>Learning to Infer: Statistical Foundations of Emergent Computation in Transformers</{heading_tag}>
<p class="metadata">Independent research · December 2026 – Present</p>
<p>Investigating the statistical and optimization principles that determine which inference algorithms transformers acquire during training.</p>'''

def current_research(heading, *, include_learning=False):
    _, title, _, status, _ = ising_paper
    entries = []
    if include_learning:
        entries.append(f'<li class="entry" id="learning-to-infer">{learning_to_infer("h3")}</li>')
    entries.append(f'''<li class="entry" id="ising-embeddings"><h3>{escape(title)}</h3>
<p class="metadata">Joint work with Alexandr Andoni · {escape(status)}</p>
<p>We investigate how functional inequalities and weak dependence can be used to embed Ising disagreement metrics in low-dimensional ℓ₁ spaces.</p></li>''')
    items = '\n'.join(entries)
    return f'''<section><h2>{heading}</h2>
<ul class="bibliography">
{items}
</ul></section>'''

def machine_learning():
    collection = 'https://www.deep-ml.com/collections/Becoming%20an%20AI%20Researcher'
    return f'''<section><h2>Machine Learning Research and Engineering</h2>
<section class="code-subsection">
<h3>I. Machine Learning Research</h3>
<article class="code-entry" id="learning-to-infer">{learning_to_infer("h4")}</article>
</section>
<section class="code-subsection">
<h3>II. Machine Learning Engineering and Research Lab</h3>
<article class="code-entry"><h4>Machine Learning Research Engineering</h4>
<p class="metadata">Ongoing</p>
<p>Mathematical derivations and implementations of machine learning algorithms, with an emphasis on model architectures, pretraining, optimization, and inference.</p>
<p class="entry-links">{resource_link('Code', 'https://github.com/manuelpaeza/ml-research-engineering-practice')} {link('Deep-ML — Becoming an AI Researcher', collection, 'Course')}</p></article>
<article class="code-entry"><h4>Machine Learning Research Lab</h4>
<p class="metadata">Ongoing</p>
<p>Computational experiments and reproductions of results from the machine learning literature, with an emphasis on learning dynamics, optimization, feature learning, and generalization.</p>
<p class="entry-links">{resource_link('Code', 'https://github.com/manuelpaeza/ml-research-lab')}</p>
<p>Planned experiments</p>
<ul class="notebook-list">
<li>Neural Network Optimization and Loss Landscapes</li>
<li>Transformers and Language Model Training</li>
<li>Diffusion Models and Reinforcement Learning</li>
</ul></article>
</section>
</section>'''

def main(preview=False):
    bio = f'''<section aria-labelledby="introduction"><h2 id="introduction">Introduction</h2>
    <p>Hello! I am a final-year M.S. student in Computer Science at Columbia University, where I am advised by {link('Alexandr Andoni','https://www.cs.columbia.edu/~andoni/')} and {link('Dmitri “Mitya” Chklovskii','https://neural-circuits-and-algorithms.github.io/')}. I previously earned B.A. degrees in Computer Science and Mathematics from {link('Columbia University','https://www.columbia.edu/')}.</p>
    <p>My research interests are in theoretical computer science, high-dimensional probability, statistical mechanics, and machine learning. I am especially interested in the computational barriers and algorithmic thresholds that arise in high-dimensional random optimization and sampling problems.</p>
    <p>More recently, I have been interested in applying ideas from high-dimensional statistics, probability, theoretical computer science, and random optimization to understand learning dynamics and the emergence of internal computational mechanisms in neural networks during training.</p></section>'''
    contacts = [('CV','manuelpaez_curriculum_vitae.pdf'),('Google Scholar','https://scholar.google.com/citations?user=C5Fel-sAAAAJ&hl=en'),('GitHub','https://github.com/manuelpaeza'),('LinkedIn','https://www.linkedin.com/in/manuelpaeza/'),('X','https://x.com/manuel_paeza')]
    home = '<div class="main-column">'+bio+'<section><h2>Selected Publications</h2>'+listing(papers,paper)+'<p>'+link('All publications →','publications.html')+'</p></section>'
    home += current_research('Current Research', include_learning=True)
    home += '<section><h2>Teaching</h2><ul class="teaching"><li>Course Assistant, CS 6998: Algorithms for Massive Data · '+link('Fall 2025','https://www.cs.columbia.edu/~andoni/algoF25/index.html')+'</li><li>Course Assistant, CS 4995: Randomized Algorithms · Fall 2024</li></ul></section>'
    home += '<section><h2>Selected Course Projects</h2>'+listing(projects[:3],project)+'<p>'+link('All projects and lecture notes →','projects.html')+'</p></section>'
    home += '<section><h2>Personal Interests</h2><p>Outside of research, I enjoy reading novels and publications such as Bloomberg, the Financial Times, and The Economist. I also enjoy ballet, opera, and orchestral performances, visiting art galleries and coffee shops, cooking, and staying active through squash, fencing, soccer, running, and tennis.</p></section></div>'
    home += f'<aside class="profile-panel" aria-label="Profile and contact"><img class="profile-photo" src="{PROFILE_PHOTO}" alt="Portrait of Manuel Paez"><div class="contact-links">'+' '.join(link(t,u,t) for t,u in contacts)+'</div><p class="contact-email">'+link('manuel.paez@columbia.edu','mailto:manuel.paez@columbia.edu','Email')+'</p></aside>'
    page('index.html','Manuel Paez','Manuel Paez — Research in theoretical computer science, applied mathematics, and machine learning.',home,True)
    pubs=''
    for category in dict.fromkeys(p[0] for p in papers): pubs+='<section><h2>'+category+'</h2>'+listing([p for p in papers if p[0]==category],paper)+'</section>'
    page('publications.html','Publications — Manuel Paez','Research papers, workshop publications, and manuscripts in preparation by Manuel Paez.',pubs)
    page('projects.html','Academic Projects — Manuel Paez',
         'Current research, course reports, and scribed lecture notes in algorithms, probability, and machine learning.',
         current_research('Current Research Project')+'<section><h2>Course Projects</h2>'+listing(projects,project)+'</section><section><h2>Lecture Notes</h2>'+listing(notes,project)+'</section>')
    code_entries=[
     ('CaImAn: Calcium and Voltage Imaging Analysis','Migrated deep-learning training, inference, and pretrained weights from TensorFlow to PyTorch. Reintegrated scalable calcium- and voltage-imaging analysis workflows and evaluated models using HPC infrastructure.', [('Code','https://github.com/flatironinstitute/CaImAn'),('Documentation','https://caiman.readthedocs.io/en/latest/'),('Release','https://github.com/flatironinstitute/CaImAn/releases/tag/v1.13.0'),('Fork','https://github.com/manuelpaeza/CaImAn')]),
     ('NeuTorch: Neuron Boundary Segmentation','Extended NeuTorch with a supervised IsoRSUNet architecture for electron-microscopy connectome segmentation. Evaluated the model on 2.1 billion annotated voxels from three wasp specimens, reducing Rand-based split error by up to 52% relative to baseline.', [('Code','https://github.com/image-infomatics/neutorch'),('Fork','https://github.com/manuelpaeza/neutorch')]),
     ('Medical Masked Autoencoder Knowledge Distillation','Implemented PyTorch knowledge-distillation pipelines to compress masked autoencoders into tiny architectures for medical image analysis. Joint course work included training, fine-tuning, and evaluation workflows.', [('Code','https://github.com/manuelpaeza/AdvTopicsDL-Project'),('Report','projects/COMS6998_AdvancedTopicDL_projectreport_paezdassumlibrandi.pdf')]),
     ('Assembly Calculus / Assemblies','Simulated project, associate, and merge operations on neuronal populations with Hebbian plasticity and inhibition. The experiments follow Papadimitriou et al.’s “Brain computation by assemblies of neurons” (PNAS, 2020).', [('Code','https://github.com/manuelpaeza/assemblies'),('Original paper','https://www.pnas.org/content/117/25/15603')]),
     ('Quantum Pattern Detection in Gravitational-Wave Data','Developed Python/Qiskit circuits using amplitude encoding and quantum-based signal-to-noise ratio estimators. Evaluated quantum and classical estimators on gravitational-wave data.', [('Code','https://github.com/manuelpaeza/quantum_pattern_algorithm')])
    ]
    code=machine_learning()+'<section><h2>Research Software and Previous Contributions</h2>'
    for title,desc,links in code_entries: code+='<article class="code-entry"><h3>'+escape(title)+'</h3><p>'+escape(desc)+'</p><p class="entry-links">'+' '.join(resource_link(t,u) for t,u in links)+'</p></article>'
    page('code.html','Code — Manuel Paez','Research software and computational projects by Manuel Paez.',code+'</section>')
    page('cv.html','Curriculum Vitae — Manuel Paez','Download Manuel Paez’s current curriculum vitae.','<section><h2>Curriculum Vitae</h2><p>Continue to '+link('the current CV (PDF)','manuelpaez_curriculum_vitae.pdf')+'.</p></section>',redirect='manuelpaez_curriculum_vitae.pdf')
    page('blog.html','Writing — Manuel Paez','Writing by Manuel Paez.','<section><h2>Writing</h2><p>Read my writing on '+link('Substack','https://substack.com/@manuelpaez')+'.</p></section>',redirect='https://substack.com/@manuelpaez')
    ml_notes.build(ROOT, page, link, preview)
    print('Generated seven static pages and registered ML articles.')

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-template", action="store_true", help="Render an unpublished article fixture for local QA")
    main(parser.parse_args().preview_template)
