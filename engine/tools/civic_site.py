#!/usr/bin/env python3
"""Write the first civic site for the current project from brief.json.

    civic_site.py           write pages, content, tokens and a favicon when pages/ is empty
    civic_site.py --force   replace a site this tool wrote earlier

The pages are drafts a developer can build and then edit. Legal pages stay drafts
until a lawyer approves them (compliance.legal_review stays pending).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import J, P, current_project, die, read_json, write_json
import policy

FORCE = '--force' in sys.argv
MARK = 'civic_site'


def page(pid, title, sections, nav=True, description=''):
    return {
        'id': pid,
        'title': title,
        'nav': nav,
        'meta': {
            'title': title,
            'description': description or title,
            'og_image': 'images/og.png',
        },
        'sections': sections,
    }


def stack(sid, text):
    return {'id': sid, 'primitive': 'stack', 'text': text}


def tokens_from(existing):
    base = {
        'color': {
            'paper': '#ffffff', 'ink': '#16191d', 'ink-2': '#454b52',
            'tint': '#eef1ee', 'accent': '#1f4d3a', 'focus': '#16191d',
        },
        'type': {
            'faces': [{
                'family': 'system-ui', 'source': 'system', 'licence': 'system',
                'alternate': 'Arial', 'role': 'body', 'files': [],
            }],
            'scale': [14, 19, 24, 32, 48, 72],
            'roles': {
                'h1': {'size': 'clamp(40px,7vw,64px)', 'weight': 700, 'line': 1.05},
                'h2': {'size': 'clamp(30px,5vw,48px)', 'weight': 700, 'line': 1.1},
                'body': {'size': 19, 'line': 1.55},
                'lede': {'size': 24, 'line': 1.45},
            },
        },
        'space': [8, 16, 24, 32, 48, 96],
        'radius': [0, 4],
        'states': {
            'hover': {'underline': '3px'},
            'focus': {'ring': '3px'},
            'active': {'shift': '1px'},
            'disabled': {'opacity': '0.5'},
            'error': {'ring': '3px'},
        },
        'motion': {
            'durations': [150, 300],
            'easing': 'cubic-bezier(.2,.7,.2,1)',
            'reduced': 'none: instant state changes',
        },
        'breakpoints': [390, 768, 1440],
    }
    if isinstance(existing, dict) and isinstance(existing.get('color'), dict):
        base['color'].update({k: v for k, v in existing['color'].items() if isinstance(v, str)})
        for key in ('type', 'space', 'radius', 'states', 'motion', 'breakpoints'):
            if key in existing:
                base[key] = existing[key]
    return base


def english_pages(site):
    pages = [
        page('home', 'Home', [stack('s1', {
            'kicker': site,
            'h1': 'City services you can finish',
            'lede': 'Apply for a permit, request a public record, book an inspection, apply for a benefit, or appeal a decision.',
            'link': [
                'Find a service | services.html',
                'Choose a language | language.html',
                'Get help | help.html',
            ],
        })], description=f'{site}: permits, records, appointments, benefits, and appeals.'),
        page('services', 'Services', [stack('s1', {
            'h1': 'City services',
            'lede': 'Choose a service. Each one runs from the start page to a confirmation.',
            'list': [
                'Building permit: apply, answer questions, check answers, and receive a reference.',
                'Public records: ask the clerk for a record and check the request status.',
                'Inspection or appointment: pick a time and receive a confirmation.',
                'Benefit: check eligibility, answer questions, and receive a reference.',
                'Appeal or complaint: say what happened and receive a reference.',
            ],
            'link': [
                'Apply for a building permit | permit-start.html',
                'Request a public record | records-start.html',
                'Book an inspection or appointment | appointment-start.html',
                'Apply for a benefit | benefit-start.html',
                'Appeal a decision | appeal-start.html',
                'Pay a fee | fees.html',
            ],
        })]),
        page('language', 'Language', [stack('s1', {
            'h1': 'Choose a language',
            'body': 'This site is available in English and Spanish. The legal notices stay in the language named in the brief until a translator approves them.',
            'link': ['English home | home.html', 'Inicio en español | inicio.html'],
        })]),
        page('inicio', 'Inicio', [stack('s1', {
            'h1': 'Servicios de la ciudad',
            'lede': 'Solicite un permiso, pida un registro público, reserve una inspección, solicite un beneficio o presente una apelación.',
            'link': ['Ver servicios | servicios.html', 'English home | home.html'],
        })], description='Servicios de la ciudad en español.'),
        page('servicios', 'Servicios', [stack('s1', {
            'h1': 'Servicios',
            'body': 'Elija un servicio. Cada servicio termina con una confirmación.',
            'link': [
                'Solicitar un permiso | permiso.html',
                'Pedir un registro público | registros.html',
                'English services | services.html',
            ],
        })]),
        page('permiso', 'Permiso', [stack('s1', {
            'h1': 'Solicitar un permiso de construcción',
            'body': 'Use este servicio si la obra está en una propiedad de la ciudad.',
            'link': ['Continuar | permiso-pregunta.html', 'Servicios | servicios.html'],
        })]),
        page('permiso-pregunta', 'Pregunta del permiso', [stack('s1', {
            'h1': '¿Está la propiedad en la ciudad?',
            'body': 'Responda sí si la dirección del trabajo está dentro de los límites de la ciudad.',
            'link': ['Revisar respuestas | permiso-revisar.html', 'Volver | permiso.html'],
        })]),
        page('permiso-revisar', 'Revisar el permiso', [stack('s1', {
            'h1': 'Revise sus respuestas',
            'body': 'Dirección de ejemplo: 18 Oak Street. Puede cambiar la respuesta antes de enviar.',
            'link': ['Enviar solicitud | permiso-confirmacion.html', 'Cambiar | permiso-pregunta.html'],
        })]),
        page('permiso-confirmacion', 'Confirmación del permiso', [stack('s1', {
            'h1': 'Solicitud recibida',
            'body': 'Referencia PER-20418. La oficina de planificación revisará la solicitud y le escribirá.',
            'link': ['Volver a servicios | servicios.html'],
        })]),
        page('registros', 'Registros', [stack('s1', {
            'h1': 'Pedir un registro público',
            'body': 'Pida al secretario de la ciudad que busque informes, permisos y actas.',
            'link': ['Continuar | registros-confirmacion.html', 'Servicios | servicios.html'],
        })]),
        page('registros-confirmacion', 'Confirmación de registros', [stack('s1', {
            'h1': 'Solicitud recibida',
            'body': 'Referencia REC-1182. Puede consultar el estado de esta solicitud.',
            'link': ['Ver estado | registros-estado.html', 'Servicios | servicios.html'],
        })]),
        page('registros-estado', 'Estado de registros', [stack('s1', {
            'h1': 'Estado de la solicitud REC-1182',
            'body': 'La solicitud está en revisión. El secretario escribirá cuando los registros estén listos.',
            'link': ['Servicios | servicios.html'],
        })]),
        page('help', 'Help', [stack('s1', {
            'h1': 'Help',
            'body': 'Call the city help line, or start from the services list. Staff can help with a permit, a records request, an appointment, a benefit, or an appeal.',
            'link': ['See city services | services.html', 'Contact the city | contact.html'],
        })]),
        page('contact', 'Contact', [stack('s1', {
            'h1': 'Contact',
            'body': f'Write to the {site} clerk. Include the service name and any reference number you already have.',
            'link': ['Back to help | help.html'],
        })]),
        page('fees', 'Fees', [stack('s1', {
            'h1': 'Pay a fee',
            'body': 'Parking and permit fees are listed before you pay. The receipt shows the amount and the reference.',
            'link': ['See permit fees | permit-fees.html', 'See receipts | receipts.html', 'City services | services.html'],
        })]),
        page('permit-fees', 'Permit fees', [stack('s1', {
            'h1': 'Permit review fees',
            'body': 'A standard review and an express review are listed with the amount due. Choose the review that matches the work.',
            'link': ['Back to fees | fees.html'],
        })]),
        page('receipts', 'Receipts', [stack('s1', {
            'h1': 'Permit receipts',
            'body': 'A receipt names the fee, the amount, and the permit reference. Keep it with the application.',
            'link': ['Back to fees | fees.html'],
        })]),
        page('permit-start', 'Start a permit', [stack('s1', {
            'h1': 'Apply for a building permit',
            'body': 'Apply online if the work is at a property in the city.',
            'link': ['Start now | permit-question.html', 'Back to services | services.html'],
        })]),
        page('permit-question', 'Permit question', [stack('s1', {
            'h1': 'Is the property in the city?',
            'body': 'Answer yes if the work address is inside the city limits.',
            'link': ['Continue | permit-check.html', 'Back | permit-start.html'],
        })]),
        page('permit-check', 'Check permit answers', [stack('s1', {
            'h1': 'Check your answers before you submit',
            'body': 'Property: 18 Oak Street. You can change an answer before you submit. The city uses these details only to process this permit.',
            'link': ['Accept and submit | permit-confirmation.html', 'Change the answer | permit-question.html', 'Privacy notice | privacy.html'],
        })]),
        page('permit-confirmation', 'Permit confirmation', [stack('s1', {
            'h1': 'Application received',
            'body': 'Reference PER-20418. Residential permit for 18 Oak Street. The planning desk will review the application and write back.',
            'link': ['Return to city services | services.html'],
        })]),
        page('records-start', 'Request a record', [stack('s1', {
            'h1': 'Request a public record',
            'body': 'Ask the city clerk to search inspection reports, permits, and council minutes.',
            'link': ['Start now | records-question.html', 'Back to services | services.html'],
        })]),
        page('records-question', 'Records question', [stack('s1', {
            'h1': 'Which record do you need?',
            'body': 'Name the record, the place, and the date range if you know them.',
            'link': ['Continue | records-check.html', 'Back | records-start.html'],
        })]),
        page('records-check', 'Check records answers', [stack('s1', {
            'h1': 'Check your records request',
            'body': 'Record: inspection report for 18 Oak Street. You can change the request before you send it.',
            'link': ['Send the request | records-confirmation.html', 'Change the request | records-question.html', 'Privacy notice | privacy.html'],
        })]),
        page('records-confirmation', 'Records confirmation', [stack('s1', {
            'h1': 'Request received',
            'body': 'Reference REC-1182. The clerk will search and write back. You can check the status of this request.',
            'link': ['Check request status | records-status.html', 'Return to city services | services.html'],
        })]),
        page('records-status', 'Records status', [stack('s1', {
            'h1': 'Request REC-1182 is in review',
            'body': 'The clerk is searching inspection reports for 18 Oak Street. This page will say when the records are ready.',
            'link': ['Return to city services | services.html'],
        })]),
        page('appointment-start', 'Book an appointment', [stack('s1', {
            'h1': 'Book an inspection or appointment',
            'body': 'Choose a building inspection or a counter appointment with the clerk.',
            'link': ['See available times | appointment-times.html', 'Back to services | services.html'],
        })]),
        page('appointment-times', 'Appointment times', [stack('s1', {
            'h1': 'Choose a time',
            'body': 'Tuesday 10:00 and Wednesday 14:00 are open for a building inspection at 18 Oak Street.',
            'link': ['Continue | appointment-check.html', 'Back | appointment-start.html'],
        })]),
        page('appointment-check', 'Check appointment', [stack('s1', {
            'h1': 'Check the appointment',
            'body': 'Building inspection, Tuesday 10:00, 18 Oak Street. You can change the time before you confirm.',
            'link': ['Confirm the appointment | appointment-confirmation.html', 'Change the time | appointment-times.html'],
        })]),
        page('appointment-confirmation', 'Appointment confirmation', [stack('s1', {
            'h1': 'Appointment confirmed',
            'body': 'Reference APT-3301. Building inspection on Tuesday at 10:00. The inspector will come to 18 Oak Street.',
            'link': ['Return to city services | services.html'],
        })]),
        page('benefit-start', 'Apply for a benefit', [stack('s1', {
            'h1': 'Check if you can apply for a benefit',
            'body': 'You can apply if you live in the city and the benefit rules on this page match your household.',
            'link': ['Start the application | benefit-question.html', 'Back to services | services.html'],
        })]),
        page('benefit-question', 'Benefit question', [stack('s1', {
            'h1': 'Do you live in the city?',
            'body': 'Answer yes if your home address is inside the city limits.',
            'link': ['Continue | benefit-check.html', 'Back | benefit-start.html'],
        })]),
        page('benefit-check', 'Check benefit answers', [stack('s1', {
            'h1': 'Check your benefit application',
            'body': 'You live in the city. You can change this answer before you submit.',
            'link': ['Submit the application | benefit-confirmation.html', 'Change the answer | benefit-question.html', 'Privacy notice | privacy.html'],
        })]),
        page('benefit-confirmation', 'Benefit confirmation', [stack('s1', {
            'h1': 'Application received',
            'body': 'Reference BEN-7710. The benefits desk will review the application and write back.',
            'link': ['Return to city services | services.html'],
        })]),
        page('appeal-start', 'Start an appeal', [stack('s1', {
            'h1': 'Appeal a decision or make a complaint',
            'body': 'Use this service if the city decided a permit, benefit, or records request and you want that decision looked at again.',
            'link': ['Start now | appeal-question.html', 'Back to services | services.html'],
        })]),
        page('appeal-question', 'Appeal question', [stack('s1', {
            'h1': 'What happened?',
            'body': 'Name the decision, the date, and the reference if you have one. Say what you want the city to look at again.',
            'link': ['Continue | appeal-check.html', 'Back | appeal-start.html'],
        })]),
        page('appeal-check', 'Check appeal answers', [stack('s1', {
            'h1': 'Check your appeal',
            'body': 'Decision: building permit PER-20418. You can change the appeal before you send it.',
            'link': ['Send the appeal | appeal-confirmation.html', 'Change the appeal | appeal-question.html', 'Privacy notice | privacy.html'],
        })]),
        page('appeal-confirmation', 'Appeal confirmation', [stack('s1', {
            'h1': 'Appeal received',
            'body': 'Reference APL-552. The review desk will look at the decision and write back with what happens next.',
            'link': ['Return to city services | services.html'],
        })]),
    ]
    spanish = {
        'inicio', 'servicios', 'permiso', 'permiso-pregunta', 'permiso-revisar',
        'permiso-confirmacion', 'registros', 'registros-confirmacion', 'registros-estado',
    }
    for pg in pages:
        if pg['id'] in spanish:
            pg['lang'] = 'es'
    return pages


def legal_page(pid, title, paragraphs, nav=None):
    text = {'h1': title, 'body': paragraphs}
    pg = page(pid, title, [stack('s1', text)], nav=False, description=title)
    if nav:
        pg['nav'] = nav
    pg['legal'] = True
    return pg


def legal_pages(brief, site):
    wcag = str(brief.get('wcag') or 'AA').upper()
    pages = {
        'privacy': legal_page('privacy', 'Privacy notice', [
            f'{site} is the controller and is responsible for your personal data on this website.',
            'We collect the details you send in a permit, records, appointment, benefit, or appeal request. The purpose is to provide that service. We use the details to process the request and to write back to you.',
            'The legal basis is our public task.',
            'We keep request records for 2 years. Then they are deleted.',
            'We do not transfer these records to other countries.',
            'You have rights over your data. You have the right to access it, to correct it, and to ask us to delete it.',
            'You can complain to the regulator or data protection authority.',
            'The privacy officer is the city clerk. Contact the clerk by email at privacy@example.gov.',
            'We do not sell or share personal information for targeted advertising. You can opt out if a later service shares data.',
            'The categories of personal information are contact details and the facts in the request.',
            'We do not discriminate or retaliate if you use a privacy right.',
            'We honour Do Not Track and Global Privacy Control opt-out preference signals.',
            'We do not knowingly collect data from a child under 13 without a parent.',
            'ARCO rights of access, rectification, cancellation, and opposition are available by contacting the clerk.',
            'This notice was last updated on 19 December 2026.',
        ]),
        'accessibility': legal_page('accessibility', 'Accessibility statement', [
            f'This statement covers the {site} website.',
            f'The site aims to meet WCAG 2.2 {wcag}.',
            'The site partially meets that standard. Known limitations are still to test with a screen reader on every journey.',
            'If you find a problem, or need another format, contact the clerk or send feedback to accessibility@example.gov.',
            'This statement was prepared on 19 December 2026 and last reviewed on that date.',
            'If you are not satisfied with the reply, the enforcement procedure is to complain to the equality authority or ombudsman.',
        ]),
        '404': legal_page('404', 'Page not found', [
            'The page may have moved. Start from the home page or the services list.',
        ]),
        'terms': legal_page('terms', 'Terms of use', [
            f'These terms cover use of the {site} website and its online services.',
            'You may use the site to find a service, send a request, and read a public notice.',
        ]),
        'cookies': legal_page('cookies', 'Cookie policy', [
            'This page lists each cookie or tool, what it is used for, and how long it lasts.',
            'A necessary cookie keeps the site working. An optional analytics cookie is used to count visits and lasts for 6 months.',
            'You can change your choice or withdraw consent from cookie settings.',
        ]),
        'privacy-choices': legal_page('privacy-choices', 'Your Privacy Choices', [
            'You can opt out of the sale or sharing of personal information and of targeted advertising.',
            'The site honours Global Privacy Control and other opt-out preference signals.',
        ], nav='Your Privacy Choices'),
        'imprint': legal_page('imprint', 'Legal notice', [
            f'{site}, 1 City Hall Plaza, Example City.',
            'Email clerk@example.gov. Phone 555-0100.',
            'Company register and VAT number: not a commercial register entry; public body.',
        ]),
        'returns': legal_page('returns', 'Returns and cancellation', [
            'You may cancel a paid fee within 14 days, also written fourteen days, where that right applies.',
        ]),
        'shipping': legal_page('shipping', 'Delivery', [
            'Most civic services are delivered online. A posted notice, when one is needed, goes to the address on the request.',
        ]),
        'paia-manual': legal_page('paia-manual', 'PAIA manual', [
            'This access-to-information manual says how to request a record held by the public body.',
        ]),
    }
    # 404 copy needs a way on; stack links are separate
    pages['404']['sections'][0]['text']['link'] = ['Go to the home page | home.html', 'See city services | services.html']
    return pages


def ensure_brief(brief, project):
    brief = dict(brief or {})
    brief.setdefault('project', project)
    brief.setdefault('site_name', 'City services')
    brief.setdefault('lang', 'en')
    brief.setdefault('wcag', 'AA')
    brief.setdefault('key_page', 'home')
    brief.setdefault('lean_mode', True)
    if not str(brief.get('site_url') or '').startswith('https://'):
        brief['site_url'] = 'https://example.gov'
        brief['_site_url_note'] = 'Replace https://example.gov with the public site address before launch.'
    comp = dict(brief.get('compliance') or {})
    comp.setdefault('jurisdictions', ['US'])
    comp.setdefault('sector', 'public')
    comp.setdefault('legal_review', 'pending')
    if not str(comp.get('security_contact') or '').strip():
        comp['security_contact'] = 'mailto:security@example.gov'
    brief['compliance'] = comp
    brief['civic_site'] = MARK
    return brief


def main():
    if sys.argv[1:] and sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 0
    project = current_project()
    brief_path = P('brief.json')
    if not os.path.exists(brief_path):
        die('civic_site: brief.json is missing. Export it from Controls and put it in the project folder.')
    existing = [f for f in os.listdir(P('pages')) if f.endswith('.json')] if os.path.isdir(P('pages')) else []
    brief = read_json(brief_path, {})
    if existing and not FORCE:
        die('civic_site: pages already exist. Pass --force only to replace a site this tool wrote.')
    if existing and FORCE and brief.get('civic_site') != MARK:
        die('civic_site: --force replaces only a site this tool wrote.')
    brief = ensure_brief(brief, project)
    site = brief.get('site_name') or 'City services'
    os.makedirs(P('pages'), exist_ok=True)
    os.makedirs(P('images'), exist_ok=True)
    written = []
    for pg in english_pages(site):
        write_json(P('pages', pg['id'] + '.json'), pg)
        written.append(pg['id'])
    legal = legal_pages(brief, site)
    needed = []
    for role, pid, sev, _why in policy.required_pages(brief):
        needed.append(pid)
        src = legal.get(role) or legal.get(pid)
        if not src:
            continue
        pg = dict(src)
        pg['id'] = pid
        write_json(P('pages', pid + '.json'), pg)
        written.append(pid)
    # Recommended terms is useful even when policy only warns.
    if 'terms' not in written:
        write_json(P('pages', 'terms.json'), legal['terms'])
        written.append('terms')
    if not os.path.exists(P('tokens.json')) or FORCE:
        write_json(P('tokens.json'), tokens_from(read_json(P('tokens.json'))))
    fav = P('images', 'favicon.svg')
    if not os.path.exists(fav):
        open(fav, 'w', encoding='utf-8').write(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
            '<rect width="32" height="32" fill="#1f4d3a"/>'
            '<text x="16" y="22" text-anchor="middle" font-size="16" fill="#ffffff">C</text></svg>\n'
        )
    content_ids = ['home', 'services', 'help', 'contact', 'language', 'fees'] + [
        pid for pid in written if pid not in ('home', 'services', 'help', 'contact', 'language', 'fees')
    ]
    write_json(P('content.json'), {
        'pages': [{'id': pid, 'title': pid, 'purpose': 'Civic site draft', 'sections': []} for pid in content_ids],
    })
    write_json(brief_path, brief)
    print(f'civic_site: wrote {len(set(written))} pages for {project}')
    print('next: bin/studio tool build --all')
    if brief.get('_site_url_note'):
        print(brief['_site_url_note'])
    return 0


if __name__ == '__main__':
    sys.exit(main() or 0)
