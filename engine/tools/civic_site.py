#!/usr/bin/env python3
"""Write the first civic site for the current project from brief.json.

    civic_site.py           write pages, partials, content, tokens and a favicon when pages/ is empty
    civic_site.py --force   replace a site this tool wrote earlier

The pages are drafts a developer can build and then edit. Journey pages use the
kit question, check-answers, services, and fee patterns. Legal pages stay drafts
until a lawyer approves them (compliance.legal_review stays pending).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import J, P, current_project, die, read_json, write_json
import policy

FORCE = '--force' in sys.argv
MARK = 'civic_site'
NAV = {'home', 'services', 'fees', 'help', 'language'}

PARTIALS = {
    'civic-services.html': '''<div class="k-comp-root civic-journey civic-services">
<h1>{{h1}}</h1>
<p class="k-lede">{{lede}}</p>
<div class="k-tpl__grid">
<div class="k-tile"><p class="k-tile__title">{{t1}}</p><p class="k-tile__body">{{d1}}</p><a class="k-btn" href="{{h1ref}}">{{a1}}</a></div>
<div class="k-tile"><p class="k-tile__title">{{t2}}</p><p class="k-tile__body">{{d2}}</p><a class="k-btn k-btn--secondary" href="{{h2ref}}">{{a2}}</a></div>
<div class="k-tile"><p class="k-tile__title">{{t3}}</p><p class="k-tile__body">{{d3}}</p><a class="k-btn k-btn--secondary" href="{{h3ref}}">{{a3}}</a></div>
<div class="k-tile"><p class="k-tile__title">{{t4}}</p><p class="k-tile__body">{{d4}}</p><a class="k-btn k-btn--secondary" href="{{h4ref}}">{{a4}}</a></div>
<div class="k-tile"><p class="k-tile__title">{{t5}}</p><p class="k-tile__body">{{d5}}</p><a class="k-btn k-btn--secondary" href="{{h5ref}}">{{a5}}</a></div>
<div class="k-tile"><p class="k-tile__title">{{t6}}</p><p class="k-tile__body">{{d6}}</p><a class="k-btn k-btn--secondary" href="{{h6ref}}">{{a6}}</a></div>
</div>
</div>
''',
    'civic-start.html': '''<div class="k-comp-root civic-journey">
<h1>{{h1}}</h1>
<p>{{body}}</p>
<p class="k-form__actions"><a class="k-btn" href="{{start_href}}">{{start}}</a>
<a class="k-link" href="{{back_href}}">{{back}}</a></p>
</div>
''',
    'civic-choice.html': '''<div class="k-comp-root civic-journey">
<a class="k-back" href="{{back_href}}">{{back}}</a>
<h1 id="question">{{h1}}</h1>
<form class="k-form" method="get" action="{{next_href}}">
<fieldset class="k-fieldset" aria-labelledby="question">
<p class="k-helper">{{hint}}</p>
<label class="k-radio"><input type="radio" name="{{field}}" value="{{v1}}" required> {{o1}}</label>
<label class="k-radio"><input type="radio" name="{{field}}" value="{{v2}}"> {{o2}}</label>
</fieldset>
<p class="k-helper">{{privacy_note}} <a class="k-link" href="privacy.html">{{privacy}}</a></p>
<div class="k-form__actions"><button class="k-btn" type="submit">{{continue}}</button></div>
</form>
</div>
''',
    'civic-text.html': '''<div class="k-comp-root civic-journey">
<a class="k-back" href="{{back_href}}">{{back}}</a>
<h1>{{h1}}</h1>
<form class="k-form" method="get" action="{{next_href}}">
<div class="k-field">
<label class="k-label" for="{{field}}">{{label}}</label>
<p class="k-helper" id="{{field}}-hint">{{hint}}</p>
<textarea class="k-textarea" id="{{field}}" name="{{field}}" aria-describedby="{{field}}-hint" required></textarea>
</div>
<p class="k-helper">{{privacy_note}} <a class="k-link" href="privacy.html">{{privacy}}</a></p>
<div class="k-form__actions"><button class="k-btn" type="submit">{{continue}}</button></div>
</form>
</div>
''',
    'civic-check.html': '''<div class="k-comp-root civic-journey">
<h1>{{h1}}</h1>
<dl class="k-summary-list">
<div class="k-summary-list__row"><dt>{{k1}}</dt><dd data-answer="{{answer}}" data-yes="{{yes_label}}" data-no="{{no_label}}">{{v1}}</dd><dd class="k-summary-list__act"><a class="k-link" href="{{c1}}">{{change}}<span class="k-vh"> {{k1}}</span></a></dd></div>
<div class="k-summary-list__row"><dt>{{k2}}</dt><dd>{{v2}}</dd><dd class="k-summary-list__act"><a class="k-link" href="{{c2}}">{{change}}<span class="k-vh"> {{k2}}</span></a></dd></div>
</dl>
<p class="k-helper">{{privacy_note}} <a class="k-link" href="privacy.html">{{privacy}}</a></p>
<p class="k-form__actions"><a class="k-btn" href="{{submit_href}}">{{submit}}</a></p>
</div>
''',
    'civic-confirm.html': '''<div class="k-comp-root civic-journey">
<div class="k-panel">
<h1 class="k-panel__title">{{h1}}</h1>
<p class="k-panel__body">{{reference}}</p>
</div>
<p>{{body}}</p>
<p class="k-form__actions"><a class="k-btn" href="{{next_href}}">{{next}}</a>
<a class="k-link" href="{{alt_href}}">{{alt}}</a></p>
</div>
''',
    'civic-fees.html': '''<div class="k-comp-root civic-journey civic-fees">
<h1>{{h1}}</h1>
<p>{{body}}</p>
<div class="civic-fee-grid">
<article class="k-product"><span class="k-tag">{{tag}}</span><h2 class="k-heading">{{n1}}</h2><p class="k-num">{{p1}}</p><p>{{b1}}</p><a class="k-btn" href="{{u1}}">{{a1}}</a></article>
<article class="k-product"><span class="k-tag">{{tag}}</span><h2 class="k-heading">{{n2}}</h2><p class="k-num">{{p2}}</p><p>{{b2}}</p><a class="k-btn k-btn--secondary" href="{{u2}}">{{a2}}</a></article>
</div>
<p><a class="k-link" href="{{back_href}}">{{back}}</a></p>
</div>
''',
    'civic-status.html': '''<div class="k-comp-root civic-journey">
<h1>{{h1}}</h1>
<form class="k-form" method="get" action="{{self_href}}">
<div class="k-field">
<label class="k-label" for="reference">{{label}}</label>
<p class="k-helper" id="reference-hint">{{hint}}</p>
<input class="k-input" id="reference" name="reference" value="{{reference}}" aria-describedby="reference-hint">
</div>
<p class="k-helper">{{privacy_note}} <a class="k-link" href="privacy.html">{{privacy}}</a></p>
<div class="k-form__actions"><button class="k-btn" type="submit">{{lookup}}</button></div>
</form>
<p>{{status}}</p>
<p><a class="k-link" href="{{back_href}}">{{back}}</a></p>
</div>
''',
}

ANSWERS_JS = '''/* Show the answer the visitor chose on the previous question page. */
(function () {
  var params = new URLSearchParams(window.location.search);
  document.querySelectorAll('[data-answer]').forEach(function (node) {
    var key = node.getAttribute('data-answer');
    if (!key || !params.has(key)) return;
    var value = params.get(key);
    var yes = node.getAttribute('data-yes');
    var no = node.getAttribute('data-no');
    if (value === 'yes' && yes) node.textContent = yes;
    else if (value === 'no' && no) node.textContent = no;
    else if (value) node.textContent = value;
  });
})();
'''

PARTIAL_CSS = '''/* civic journey drafts written by civic_site.py */
.k-body main, .k-header, .k-footer { padding-left: 1.25rem; padding-right: 1.25rem; }
.k-body main { padding-top: 1rem; padding-bottom: 2rem; }
.k-navlist a, .k-footlinks a, .k-brand, .k-links a { color: var(--c-ink, #16191d); }
.civic-journey { display: grid; gap: 1rem; max-width: 46rem; }
.civic-journey h1, .civic-journey p { margin: 0; }
.civic-journey .k-form { max-width: 36rem; }
.civic-journey .k-tile { display: grid; gap: 0.65rem; align-content: start; max-width: none; }
.civic-journey .k-tile .k-btn { justify-self: start; }
.civic-services .k-tpl__grid { grid-template-columns: repeat(auto-fit, minmax(14rem, 1fr)); }
.civic-fee-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(14rem, 1fr)); }
.civic-journey .k-product { max-width: none; }
.civic-journey .k-panel { text-align: left; }
'''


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


def part(name, text):
    return {'id': 's1', 'partial': name, 'text': text}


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


def choice(pid, title, h1, hint, field, o1, o2, nxt, back, es=False):
    text = {
        'h1': h1, 'legend': h1, 'hint': hint, 'field': field,
        'v1': 'yes' if o1 in ('Yes', 'Sí') else o1, 'o1': o1,
        'v2': 'no' if o2 in ('No',) else o2, 'o2': o2,
        'next_href': nxt, 'back_href': back,
        'back': 'Volver' if es else 'Back',
        'continue': 'Continuar' if es else 'Continue',
        'privacy': 'Aviso de privacidad' if es else 'Privacy notice',
        'privacy_note': 'La ciudad usa esta respuesta solo para tramitar esta solicitud.' if es
        else 'The city uses this answer only to process this request.',
    }
    return page(pid, title, [part('civic-choice', text)], nav=False)


def text_q(pid, title, h1, label, hint, field, nxt, back, es=False):
    text = {
        'h1': h1, 'label': label, 'hint': hint, 'field': field,
        'next_href': nxt, 'back_href': back,
        'back': 'Volver' if es else 'Back',
        'continue': 'Continuar' if es else 'Continue',
        'privacy': 'Aviso de privacidad' if es else 'Privacy notice',
        'privacy_note': 'La ciudad usa estos datos solo para tramitar esta solicitud.' if es
        else 'The city uses these details only to process this request.',
    }
    return page(pid, title, [part('civic-text', text)], nav=False)


def check(pid, title, h1, k1, v1, c1, k2, v2, c2, submit, submit_href, es=False, answer='', yes_label='', no_label=''):
    text = {
        'h1': h1, 'k1': k1, 'v1': v1, 'c1': c1, 'k2': k2, 'v2': v2, 'c2': c2,
        'answer': answer, 'yes_label': yes_label, 'no_label': no_label,
        'change': 'Cambiar' if es else 'Change',
        'submit': submit, 'submit_href': submit_href,
        'privacy': 'Aviso de privacidad' if es else 'Privacy notice',
        'privacy_note': 'La ciudad usa estos datos solo para tramitar esta solicitud.' if es
        else 'The city uses these details only to process this request.',
    }
    pg = page(pid, title, [part('civic-check', text)], nav=False)
    pg['scripts'] = ['civic-answers.js']
    return pg


def confirm(pid, title, h1, reference, body, next_href, next_label, alt_href, alt_label):
    return page(pid, title, [part('civic-confirm', {
        'h1': h1, 'reference': reference, 'body': body,
        'next_href': next_href, 'next': next_label,
        'alt_href': alt_href, 'alt': alt_label,
    })], nav=False)


def start(pid, title, h1, body, start_href, start_label, back_href, back_label):
    return page(pid, title, [part('civic-start', {
        'h1': h1, 'body': body, 'start_href': start_href, 'start': start_label,
        'back_href': back_href, 'back': back_label,
    })], nav=False)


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
        page('services', 'Services', [part('civic-services', {
            'h1': 'City services',
            'lede': 'Choose a service. Each card names the office and the next step.',
            't1': 'Permits', 'd1': 'Building, event, and park permits', 'a1': 'Apply', 'h1ref': 'permit-start.html',
            't2': 'Fees', 'd2': 'Pay a parking or permit fee', 'a2': 'Open', 'h2ref': 'fees.html',
            't3': 'Records', 'd3': 'Request a public record', 'a3': 'Request', 'h3ref': 'records-start.html',
            't4': 'Appointments', 'd4': 'Book an inspection or a counter visit', 'a4': 'Book', 'h4ref': 'appointment-start.html',
            't5': 'Benefits', 'd5': 'Apply for a city benefit', 'a5': 'Apply', 'h5ref': 'benefit-start.html',
            't6': 'Appeals', 'd6': 'Appeal a decision or file a complaint', 'a6': 'Appeal', 'h6ref': 'appeal-start.html',
        })]),
        page('language', 'Language', [stack('s1', {
            'h1': 'Choose a language',
            'body': 'This site is available in English and Spanish. The legal notices stay in the language named in the brief until a translator approves them.',
            'link': ['English home | home.html', 'Inicio en español | inicio.html'],
        })]),
        page('inicio', 'Inicio', [stack('s1', {
            'h1': 'Servicios de la ciudad',
            'lede': 'Solicite un permiso, pida un registro público, reserve una inspección, solicite un beneficio o presente una apelación.',
            'link': ['Servicios | servicios.html', 'English home | home.html'],
        })], nav=False, description='Servicios de la ciudad en español.'),
        page('servicios', 'Servicios', [part('civic-services', {
            'h1': 'Servicios de la ciudad',
            'lede': 'Elija un servicio. Cada tarjeta nombra la oficina y el siguiente paso.',
            't1': 'Permisos', 'd1': 'Permisos de obra, eventos y parques', 'a1': 'Solicitar', 'h1ref': 'permiso.html',
            't2': 'Tarifas', 'd2': 'Pague una tarifa de estacionamiento o permiso', 'a2': 'Abrir', 'h2ref': 'tarifas.html',
            't3': 'Registros', 'd3': 'Pida un registro público', 'a3': 'Pedir', 'h3ref': 'registros.html',
            't4': 'Citas', 'd4': 'Reserve una inspección o una cita en ventanilla', 'a4': 'Reservar', 'h4ref': 'cita.html',
            't5': 'Beneficios', 'd5': 'Solicite un beneficio de la ciudad', 'a5': 'Solicitar', 'h5ref': 'beneficio.html',
            't6': 'Apelaciones', 'd6': 'Apele una decisión o presente una queja', 'a6': 'Apelar', 'h6ref': 'apelacion.html',
        })], nav=False),
        start('permiso', 'Permiso', 'Solicitar un permiso de construcción',
              'Use este servicio si la obra está en una propiedad de la ciudad.',
              'permiso-pregunta.html', 'Empezar', 'servicios.html', 'Servicios'),
        choice('permiso-pregunta', 'Pregunta del permiso', '¿Está la propiedad en la ciudad?',
               'Responda sí si la dirección del trabajo está dentro de los límites de la ciudad.',
               'in-city', 'Sí', 'No', 'permiso-revisar.html', 'permiso.html', es=True),
        check('permiso-revisar', 'Revisar el permiso', 'Revise sus respuestas antes de enviar',
              'Propiedad', 'En la ciudad', 'permiso-pregunta.html',
              'Dirección', '18 Oak Street', 'permiso-pregunta.html',
              'Aceptar y enviar', 'permiso-confirmacion.html', es=True,
              answer='in-city', yes_label='En la ciudad', no_label='Fuera de la ciudad'),
        confirm('permiso-confirmacion', 'Confirmación del permiso', 'Solicitud recibida',
                'Referencia PER-20418', 'La oficina de planificación revisará la solicitud y le escribirá.',
                'servicios.html', 'Volver a servicios', 'inicio.html', 'Inicio'),
        start('registros', 'Registros', 'Pedir un registro público',
              'Pida al secretario de la ciudad que busque informes, permisos y actas.',
              'registros-pregunta.html', 'Empezar', 'servicios.html', 'Servicios'),
        text_q('registros-pregunta', 'Pregunta de registros', '¿Qué registro necesita?',
               'Registro', 'Nombre el registro, el lugar y el rango de fechas si los conoce.',
               'record', 'registros-revisar.html', 'registros.html', es=True),
        check('registros-revisar', 'Revisar registros', 'Revise su solicitud de registro',
              'Registro', 'Informe de inspección', 'registros-pregunta.html',
              'Lugar', '18 Oak Street', 'registros-pregunta.html',
              'Enviar la solicitud', 'registros-confirmacion.html', es=True, answer='record'),
        confirm('registros-confirmacion', 'Confirmación de registros', 'Solicitud recibida',
                'Referencia REC-1182', 'El secretario buscará el registro y le escribirá.',
                'registros-estado.html', 'Ver estado', 'servicios.html', 'Servicios'),
        page('registros-estado', 'Estado de registros', [part('civic-status', {
            'h1': 'Estado de la solicitud',
            'label': 'Número de referencia',
            'hint': 'Este borrador muestra la solicitud REC-1182.',
            'reference': 'REC-1182',
            'self_href': 'registros-estado.html',
            'lookup': 'Consultar',
            'status': 'La solicitud REC-1182 está en revisión. El secretario escribirá cuando los registros estén listos.',
            'privacy_note': 'La ciudad usa la referencia solo para mostrar esta solicitud.',
            'privacy': 'Aviso de privacidad',
            'back_href': 'servicios.html', 'back': 'Servicios',
        })], nav=False),
        start('cita', 'Cita', 'Reservar una inspección o una cita',
              'Elija una inspección de obra o una cita en ventanilla con el secretario.',
              'cita-horarios.html', 'Ver horarios', 'servicios.html', 'Servicios'),
        choice('cita-horarios', 'Horarios', 'Elija un horario',
               'El martes a las 10:00 y el miércoles a las 14:00 están libres para una inspección en 18 Oak Street.',
               'slot', 'Martes 10:00', 'Miércoles 14:00', 'cita-revisar.html', 'cita.html', es=True),
        check('cita-revisar', 'Revisar la cita', 'Revise la cita',
              'Servicio', 'Inspección de obra', 'cita-horarios.html',
              'Horario', 'Martes 10:00', 'cita-horarios.html',
              'Confirmar la cita', 'cita-confirmacion.html', es=True, answer='slot'),
        confirm('cita-confirmacion', 'Confirmación de la cita', 'Cita confirmada',
                'Referencia APT-3301', 'La inspección es el martes a las 10:00 en 18 Oak Street.',
                'servicios.html', 'Volver a servicios', 'inicio.html', 'Inicio'),
        start('beneficio', 'Beneficio', 'Solicitar un beneficio',
              'Puede solicitarlo si vive en la ciudad y las reglas de esta página coinciden con su hogar.',
              'beneficio-pregunta.html', 'Empezar', 'servicios.html', 'Servicios'),
        choice('beneficio-pregunta', 'Pregunta del beneficio', '¿Vive en la ciudad?',
               'Responda sí si su domicilio está dentro de los límites de la ciudad.',
               'lives-in-city', 'Sí', 'No', 'beneficio-revisar.html', 'beneficio.html', es=True),
        check('beneficio-revisar', 'Revisar el beneficio', 'Revise su solicitud de beneficio',
              'Residencia', 'Vive en la ciudad', 'beneficio-pregunta.html',
              'Hogar', 'Una persona solicitante', 'beneficio-pregunta.html',
              'Enviar la solicitud', 'beneficio-confirmacion.html', es=True,
              answer='lives-in-city', yes_label='Vive en la ciudad', no_label='No vive en la ciudad'),
        confirm('beneficio-confirmacion', 'Confirmación del beneficio', 'Solicitud recibida',
                'Referencia BEN-7710', 'La oficina de beneficios revisará la solicitud y le escribirá.',
                'servicios.html', 'Volver a servicios', 'inicio.html', 'Inicio'),
        start('apelacion', 'Apelación', 'Apelar una decisión o presentar una queja',
              'Use este servicio si la ciudad decidió un permiso, un beneficio o un registro y usted quiere que se revise.',
              'apelacion-pregunta.html', 'Empezar', 'servicios.html', 'Servicios'),
        text_q('apelacion-pregunta', 'Pregunta de la apelación', '¿Qué ocurrió?',
               'Qué ocurrió', 'Nombre la decisión, la fecha y la referencia si la tiene.',
               'appeal', 'apelacion-revisar.html', 'apelacion.html', es=True),
        check('apelacion-revisar', 'Revisar la apelación', 'Revise su apelación',
              'Decisión', 'Permiso PER-20418', 'apelacion-pregunta.html',
              'Pedido', 'Revisar la decisión', 'apelacion-pregunta.html',
              'Enviar la apelación', 'apelacion-confirmacion.html', es=True, answer='appeal'),
        confirm('apelacion-confirmacion', 'Confirmación de la apelación', 'Apelación recibida',
                'Referencia APL-552', 'La oficina de revisión estudiará la decisión y le escribirá.',
                'servicios.html', 'Volver a servicios', 'inicio.html', 'Inicio'),
        page('tarifas', 'Tarifas', [part('civic-fees', {
            'h1': 'Pagar una tarifa',
            'body': 'La tarifa se muestra antes de pagar. Este borrador no cobra una tarjeta. El pago se completa en caja o con el servicio de pago de la ciudad.',
            'tag': 'Tarifa',
            'n1': 'Estacionamiento residencial', 'p1': '$40.00', 'b1': 'Permiso de estacionamiento para un vehículo en la ciudad.',
            'a1': 'Ver el recibo', 'u1': 'recibos.html',
            'n2': 'Revisión de permiso', 'p2': '$85.00', 'b2': 'La revisión estándar y la revisión urgente tienen montos distintos.',
            'a2': 'Ver tarifas del permiso', 'u2': 'tarifas-permiso.html',
            'back_href': 'servicios.html', 'back': 'Servicios',
        })], nav=False),
        page('tarifas-permiso', 'Tarifas del permiso', [part('civic-fees', {
            'h1': 'Tarifas de revisión del permiso',
            'body': 'Elija la revisión que corresponde a la obra. El monto se muestra antes de pagar.',
            'tag': 'Tarifa',
            'n1': 'Revisión estándar', 'p1': '$85.00', 'b1': 'Revisión ordinaria de un permiso de construcción.',
            'a1': 'Ver el recibo', 'u1': 'recibos.html',
            'n2': 'Revisión urgente', 'p2': '$140.00', 'b2': 'Revisión más rápida cuando el calendario de la obra lo pide.',
            'a2': 'Ver el recibo', 'u2': 'recibos.html',
            'back_href': 'tarifas.html', 'back': 'Tarifas',
        })], nav=False),
        page('recibos', 'Recibos', [stack('s1', {
            'h1': 'Recibo de tarifa',
            'body': 'Estacionamiento residencial, $40.00. Referencia FEE-440. Guarde el recibo con la solicitud.',
            'link': ['Volver a tarifas | tarifas.html'],
        })], nav=False),
        page('ayuda', 'Ayuda', [stack('s1', {
            'h1': 'Ayuda',
            'body': 'Llame a la línea de ayuda de la ciudad, o empiece en la lista de servicios. El personal puede ayudar con un permiso, un registro, una cita, un beneficio o una apelación.',
            'link': ['Servicios | servicios.html', 'English help | help.html'],
        })], nav=False),
        page('help', 'Help', [stack('s1', {
            'h1': 'Help',
            'body': 'Call the city help line, or start from the services list. Staff can help with a permit, a records request, an appointment, a benefit, or an appeal.',
            'link': ['See city services | services.html', 'Contact the city | contact.html'],
        })]),
        page('contact', 'Contact', [stack('s1', {
            'h1': 'Contact',
            'body': f'Write to the {site} clerk. Include the service name and any reference number you already have.',
            'link': ['Back to help | help.html'],
        })], nav=False),
        page('fees', 'Fees', [part('civic-fees', {
            'h1': 'Pay a fee',
            'body': 'The amount is listed before you pay. This draft does not charge a card. Payment is completed with the cashier or the live payment service.',
            'tag': 'Fee',
            'n1': 'Residential parking', 'p1': '$40.00', 'b1': 'Parking permit for one vehicle in the city.',
            'a1': 'See the receipt', 'u1': 'receipts.html',
            'n2': 'Permit review', 'p2': '$85.00', 'b2': 'Standard and express review have different amounts.',
            'a2': 'See permit fees', 'u2': 'permit-fees.html',
            'back_href': 'services.html', 'back': 'City services',
        })]),
        page('permit-fees', 'Permit fees', [part('civic-fees', {
            'h1': 'Permit review fees',
            'body': 'Choose the review that matches the work. The amount is listed before you pay.',
            'tag': 'Fee',
            'n1': 'Standard review', 'p1': '$85.00', 'b1': 'Ordinary review of a building permit.',
            'a1': 'See the receipt', 'u1': 'receipts.html',
            'n2': 'Express review', 'p2': '$140.00', 'b2': 'Faster review when the work schedule needs it.',
            'a2': 'See the receipt', 'u2': 'receipts.html',
            'back_href': 'fees.html', 'back': 'Back to fees',
        })], nav=False),
        page('receipts', 'Receipts', [stack('s1', {
            'h1': 'Fee receipt',
            'body': 'Residential parking, $40.00. Reference FEE-440. Keep the receipt with the application.',
            'link': ['Back to fees | fees.html'],
        })], nav=False),
        start('permit-start', 'Start a permit', 'Apply for a building permit',
              'Apply online if the work is at a property in the city.',
              'permit-question.html', 'Start now', 'services.html', 'Back to services'),
        choice('permit-question', 'Permit question', 'Is the property in the city?',
               'Answer yes if the work address is inside the city limits.',
               'in-city', 'Yes', 'No', 'permit-check.html', 'permit-start.html'),
        check('permit-check', 'Check permit answers', 'Check your answers before you submit',
              'Property', 'In the city', 'permit-question.html',
              'Address', '18 Oak Street', 'permit-question.html',
              'Accept and submit', 'permit-confirmation.html',
              answer='in-city', yes_label='In the city', no_label='Outside the city'),
        confirm('permit-confirmation', 'Permit confirmation', 'Application received',
                'Reference PER-20418', 'Residential permit for 18 Oak Street. The planning desk will review the application and write back.',
                'services.html', 'Return to city services', 'fees.html', 'Pay a fee'),
        start('records-start', 'Request a record', 'Request a public record',
              'Ask the city clerk to search inspection reports, permits, and council minutes.',
              'records-question.html', 'Start now', 'services.html', 'Back to services'),
        text_q('records-question', 'Records question', 'Which record do you need?',
               'Record', 'Name the record, the place, and the date range if you know them.',
               'record', 'records-check.html', 'records-start.html'),
        check('records-check', 'Check records answers', 'Check your records request',
              'Record', 'Inspection report', 'records-question.html',
              'Place', '18 Oak Street', 'records-question.html',
              'Send the request', 'records-confirmation.html', answer='record'),
        confirm('records-confirmation', 'Records confirmation', 'Request received',
                'Reference REC-1182', 'The clerk will search and write back. You can check the status of this request.',
                'records-status.html', 'Check request status', 'services.html', 'Return to city services'),
        page('records-status', 'Records status', [part('civic-status', {
            'h1': 'Request status',
            'label': 'Reference number',
            'hint': 'This draft shows request REC-1182.',
            'reference': 'REC-1182',
            'self_href': 'records-status.html',
            'lookup': 'Look up',
            'status': 'Request REC-1182 is in review. The clerk will write when the records are ready.',
            'privacy_note': 'The city uses the reference only to show this request.',
            'privacy': 'Privacy notice',
            'back_href': 'services.html', 'back': 'Return to city services',
        })], nav=False),
        start('appointment-start', 'Book an appointment', 'Book an inspection or appointment',
              'Choose a building inspection or a counter appointment with the clerk.',
              'appointment-times.html', 'See available times', 'services.html', 'Back to services'),
        choice('appointment-times', 'Appointment times', 'Choose a time',
               'Tuesday 10:00 and Wednesday 14:00 are open for a building inspection at 18 Oak Street.',
               'slot', 'Tuesday 10:00', 'Wednesday 14:00', 'appointment-check.html', 'appointment-start.html'),
        check('appointment-check', 'Check appointment', 'Check the appointment',
              'Service', 'Building inspection', 'appointment-times.html',
              'Time', 'Tuesday 10:00', 'appointment-times.html',
              'Confirm the appointment', 'appointment-confirmation.html', answer='slot'),
        confirm('appointment-confirmation', 'Appointment confirmation', 'Appointment confirmed',
                'Reference APT-3301', 'Building inspection on Tuesday at 10:00. The inspector will come to 18 Oak Street.',
                'services.html', 'Return to city services', 'home.html', 'Home'),
        start('benefit-start', 'Apply for a benefit', 'Check if you can apply for a benefit',
              'You can apply if you live in the city and the benefit rules on this page match your household.',
              'benefit-question.html', 'Start the application', 'services.html', 'Back to services'),
        choice('benefit-question', 'Benefit question', 'Do you live in the city?',
               'Answer yes if your home address is inside the city limits.',
               'lives-in-city', 'Yes', 'No', 'benefit-check.html', 'benefit-start.html'),
        check('benefit-check', 'Check benefit answers', 'Check your benefit application',
              'Residence', 'Lives in the city', 'benefit-question.html',
              'Household', 'One applicant', 'benefit-question.html',
              'Submit the application', 'benefit-confirmation.html',
              answer='lives-in-city', yes_label='Lives in the city', no_label='Does not live in the city'),
        confirm('benefit-confirmation', 'Benefit confirmation', 'Application received',
                'Reference BEN-7710', 'The benefits desk will review the application and write back.',
                'services.html', 'Return to city services', 'home.html', 'Home'),
        start('appeal-start', 'Start an appeal', 'Appeal a decision or make a complaint',
              'Use this service if the city decided a permit, benefit, or records request and you want that decision looked at again.',
              'appeal-question.html', 'Start now', 'services.html', 'Back to services'),
        text_q('appeal-question', 'Appeal question', 'What happened?',
               'What happened', 'Name the decision, the date, and the reference if you have one. Say what you want the city to look at again.',
               'appeal', 'appeal-check.html', 'appeal-start.html'),
        check('appeal-check', 'Check appeal answers', 'Check your appeal',
              'Decision', 'Building permit PER-20418', 'appeal-question.html',
              'Ask', 'Look at the decision again', 'appeal-question.html',
              'Send the appeal', 'appeal-confirmation.html', answer='appeal'),
        confirm('appeal-confirmation', 'Appeal confirmation', 'Appeal received',
                'Reference APL-552', 'The review desk will look at the decision and write back with what happens next.',
                'services.html', 'Return to city services', 'home.html', 'Home'),
    ]
    spanish = {pg['id'] for pg in pages if pg['id'] in {
        'inicio', 'servicios', 'permiso', 'permiso-pregunta', 'permiso-revisar', 'permiso-confirmacion',
        'registros', 'registros-pregunta', 'registros-revisar', 'registros-confirmacion', 'registros-estado',
        'cita', 'cita-horarios', 'cita-revisar', 'cita-confirmacion',
        'beneficio', 'beneficio-pregunta', 'beneficio-revisar', 'beneficio-confirmacion',
        'apelacion', 'apelacion-pregunta', 'apelacion-revisar', 'apelacion-confirmacion',
        'tarifas', 'tarifas-permiso', 'recibos', 'ayuda',
    }}
    for pg in pages:
        if pg['id'] not in NAV:
            pg['nav'] = False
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


def write_partials():
    os.makedirs(P('partials'), exist_ok=True)
    for name, html in PARTIALS.items():
        path = P('partials', name)
        if FORCE or not os.path.exists(path):
            open(path, 'w', encoding='utf-8').write(html)
    css = P('partials', 'civic-journey.css')
    if FORCE or not os.path.exists(css):
        open(css, 'w', encoding='utf-8').write(PARTIAL_CSS)
    os.makedirs(P('scripts'), exist_ok=True)
    script = P('scripts', 'civic-answers.js')
    if FORCE or not os.path.exists(script):
        open(script, 'w', encoding='utf-8').write(ANSWERS_JS)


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
    write_partials()
    written = []
    for pg in english_pages(site):
        write_json(P('pages', pg['id'] + '.json'), pg)
        written.append(pg['id'])
    legal = legal_pages(brief, site)
    for role, pid, sev, _why in policy.required_pages(brief):
        src = legal.get(role) or legal.get(pid)
        if not src:
            continue
        pg = dict(src)
        pg['id'] = pid
        write_json(P('pages', pid + '.json'), pg)
        written.append(pid)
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
