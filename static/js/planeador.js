// =============================================
//  PLANEADOR DE EVENTOS INCLUSIVOS - app.js
// =============================================

const STORAGE_KEY = 'eventos_inclusivos';

// ── Estado global ────────────────────────────
let eventos = [];
let eventoActualId = null;
let materiales = [];
let numActividades = 1;

// ── Inicialización ───────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  cargarDesdeStorage();
  renderListaEventos();
  actualizarProgreso();

  // Progreso dinámico al escribir
  document.getElementById('form-evento').addEventListener('input', actualizarProgreso);
  document.getElementById('form-evento').addEventListener('change', actualizarProgreso);

  // Insertar barra de progreso en el primer card
  const primerCard = document.getElementById('seccion-1');
  const progressHTML = `
    <div style="padding: 0 24px 16px;" id="progress-area">
      <div class="progress-bar-wrap">
        <div class="progress-bar-fill" id="progress-fill" style="width:0%"></div>
      </div>
      <p class="progress-label" id="progress-label">Formulario vacío — completa los campos para guardar</p>
    </div>
  `;
  primerCard.querySelector('.card-body').insertAdjacentHTML('beforebegin', progressHTML);

  // Pre-cargar el evento de ejemplo del enunciado
  cargarEjemplo();

  // Calcular tiempo total en tiempo real
  ['dur-fase1','dur-fase2','dur-fase3','dur-fase4'].forEach(id => {
    document.getElementById(id)?.addEventListener('input', calcularTiempoTotal);
  });
});

// ── Ejemplo precargado ───────────────────────
function cargarEjemplo() {
  // Solo si no hay ningún evento guardado
  if (eventos.length > 0) return;

  document.getElementById('nombre-evento').value = 'Campamento de Entrenamiento';
  document.getElementById('municipio').value = 'Sabaneta';
  document.getElementById('responsable').value = 'Elkin Gutiérrez';
  document.getElementById('fecha').value = '2026-05-20';
  document.getElementById('lugar').value = 'Dojo Heikigani';
  document.getElementById('objetivo').value = 'Practicar las katas de judo como forma de actividad física.';
  document.getElementById('num-participantes').value = '20';
  document.getElementById('inicio').value = 'Protocolo de bienvenida y calentamiento general';

  // Primera actividad
  const actInput = document.querySelector('.act-input');
  if (actInput) actInput.value = 'Desplazamientos básicos';

  // Checkboxes
  document.getElementById('tipo-deportivo').checked = true;
  document.getElementById('fmt-festival').checked = true;

  // Ejemplo de edad → selecciona automáticamente Senior
  const edadInput = document.getElementById('edad-participante');
  if (edadInput) { edadInput.value = 25; detectarCategoriaPorEdad(25); }

  // Trigger visual refresh on check-cards
  document.querySelectorAll('.check-card input').forEach(cb => {
    cb.dispatchEvent(new Event('change', { bubbles: true }));
  });

  actualizarProgreso();
}

// ── Detector de categoría por edad ───────────
const CATEGORIAS_EDAD = [
  { cat: 'Pre-infantil', emoji: '👶', min: 4,  max: 7,  rango: '4 – 7 años',   id: 'pob-preinfantil' },
  { cat: 'Infantil A',  emoji: '🧒', min: 8,  max: 9,  rango: '8 – 9 años',   id: 'pob-infantilA'   },
  { cat: 'Infantil B',  emoji: '🧒', min: 10, max: 11, rango: '10 – 11 años', id: 'pob-infantilB'   },
  { cat: 'Infantil C',  emoji: '🧒', min: 12, max: 13, rango: '12 – 13 años', id: 'pob-infantilC'   },
  { cat: 'Cadete',      emoji: '🧑', min: 14, max: 15, rango: '14 – 15 años', id: 'pob-cadete'       },
  { cat: 'Juvenil',     emoji: '🧑', min: 16, max: 17, rango: '16 – 17 años', id: 'pob-juvenil'      },
  { cat: 'Junior',      emoji: '🧑', min: 18, max: 20, rango: '18 – 20 años', id: 'pob-junior'       },
  { cat: 'Senior',      emoji: '🧑‍🦱', min: 21, max: 35, rango: '21 – 35 años', id: 'pob-senior'    },
  { cat: 'Master',      emoji: '🧔', min: 36, max: 49, rango: '36 – 49 años', id: 'pob-master'       },
  { cat: 'Adulto mayor',emoji: '🧓', min: 50, max: 99, rango: '50+ años',     id: 'pob-adulto'       },
];

function detectarCategoriaPorEdad(valorEdad) {
  const edad  = parseInt(valorEdad);
  const badge = document.getElementById('categoria-detectada');

  // Sin edad válida → ocultar badge
  if (!valorEdad || isNaN(edad) || edad < 4 || edad > 99) {
    badge.classList.add('hidden');
    return;
  }

  const match = CATEGORIAS_EDAD.find(c => edad >= c.min && edad <= c.max);
  if (!match) return;

  // Mostrar badge animado
  document.getElementById('cat-emoji').textContent  = match.emoji;
  document.getElementById('cat-nombre').textContent = match.cat;
  document.getElementById('cat-rango').textContent  = match.rango;
  badge.classList.remove('hidden');

  actualizarProgreso();
}

// ── Toggle tabla de referencia ────────────────
function toggleTabla() {
  const tabla = document.getElementById('cat-tabla');
  tabla.classList.toggle('hidden');
}

// Devuelve la categoría detectada como texto (para guardar)
function getCategoriaActual() {
  const nombre = document.getElementById('cat-nombre')?.textContent?.trim();
  return nombre || '';
}

// ── Progreso ─────────────────────────────────
function actualizarProgreso() {
  const campos = [
    'nombre-evento', 'municipio', 'responsable', 'fecha',
    'lugar', 'objetivo', 'num-participantes', 'inicio',
    'recursos-economicos', 'recursos-humanos'
  ];

  let llenos = 0;
  campos.forEach(id => {
    const el = document.getElementById(id);
    if (el && el.value.trim() !== '') llenos++;
  });

  // Checkboxes (al menos uno de cada grupo)
  const poblacion = document.querySelectorAll('[name="poblacion"]:checked').length;
  const tipo = document.querySelectorAll('[name="tipo"]:checked').length;
  const formato = document.querySelectorAll('[name="formato"]:checked').length;

  if (poblacion > 0) llenos++;
  if (tipo > 0) llenos++;
  if (formato > 0) llenos++;

  const total = campos.length + 3;
  const pct = Math.round((llenos / total) * 100);

  const fill = document.getElementById('progress-fill');
  const label = document.getElementById('progress-label');
  if (!fill || !label) return;

  fill.style.width = pct + '%';

  if (pct === 0)        label.textContent = 'Formulario vacío — completa los campos para guardar';
  else if (pct < 40)    label.textContent = `${pct}% completado — ¡Sigue adelante!`;
  else if (pct < 80)    label.textContent = `${pct}% completado — Casi listo`;
  else if (pct < 100)   label.textContent = `${pct}% completado — ¡Muy bien!`;
  else                  label.textContent = '✅ Formato completado al 100%';
}

// ── Materiales (Tags) ────────────────────────
function agregarMaterial(event) {
  if (event.key !== 'Enter') return;
  event.preventDefault();

  const input = document.getElementById('input-material');
  const val = input.value.trim();
  if (!val || materiales.includes(val)) { input.value = ''; return; }

  materiales.push(val);
  renderTags();
  input.value = '';
}

function eliminarMaterial(idx) {
  materiales.splice(idx, 1);
  renderTags();
}

function renderTags() {
  const container = document.getElementById('tags-materiales');
  container.innerHTML = materiales.map((m, i) => `
    <span class="tag">
      ${m}
      <button class="tag-remove" type="button" onclick="eliminarMaterial(${i})" title="Eliminar">✕</button>
    </span>
  `).join('');
}

// ── Actividades ──────────────────────────────
function agregarActividad() {
  numActividades++;
  const container = document.getElementById('actividades-container');
  const div = document.createElement('div');
  div.className = 'actividad-item';
  div.dataset.num = numActividades;
  div.innerHTML = `
    <div class="form-group full">
      <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">
        <label>Actividad ${numActividades}</label>
        <button type="button" class="btn-mini del" onclick="eliminarActividad(this)">✕ Eliminar</button>
      </div>
      <div class="actividad-row">
        <input type="text" class="act-input" placeholder="Nombre de la actividad" />
        <textarea class="act-desc" rows="2" placeholder="Descripción (opcional)"></textarea>
      </div>
    </div>
  `;
  container.appendChild(div);
  div.querySelector('input').focus();
}

function eliminarActividad(btn) {
  btn.closest('.actividad-item').remove();
  // Re-numerar
  document.querySelectorAll('.actividad-item').forEach((el, i) => {
    const label = el.querySelector('label');
    if (label) label.textContent = `Actividad ${i + 1}`;
    el.dataset.num = i + 1;
  });
  numActividades = document.querySelectorAll('.actividad-item').length;
}

function getActividades() {
  const items = document.querySelectorAll('.actividad-item');
  return Array.from(items).map((el, i) => ({
    nombre: el.querySelector('.act-input')?.value.trim() || '',
    descripcion: el.querySelector('.act-desc')?.value.trim() || ''
  })).filter(a => a.nombre);
}

function setActividades(lista) {
  const container = document.getElementById('actividades-container');
  container.innerHTML = '';
  numActividades = 0;

  if (!lista || lista.length === 0) {
    numActividades = 1;
    container.innerHTML = `
      <div class="actividad-item" data-num="1">
        <div class="form-group full">
          <label>Actividad 1</label>
          <div class="actividad-row">
            <input type="text" class="act-input" placeholder="Nombre de la actividad" />
            <textarea class="act-desc" rows="2" placeholder="Descripción (opcional)"></textarea>
          </div>
        </div>
      </div>
    `;
    return;
  }

  lista.forEach((act, i) => {
    numActividades++;
    const div = document.createElement('div');
    div.className = 'actividad-item';
    div.dataset.num = i + 1;
    div.innerHTML = `
      <div class="form-group full">
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">
          <label>Actividad ${i + 1}</label>
          ${i > 0 ? `<button type="button" class="btn-mini del" onclick="eliminarActividad(this)">✕ Eliminar</button>` : ''}
        </div>
        <div class="actividad-row">
          <input type="text" class="act-input" value="${escHtml(act.nombre)}" placeholder="Nombre de la actividad" />
          <textarea class="act-desc" rows="2" placeholder="Descripción (opcional)">${escHtml(act.descripcion)}</textarea>
        </div>
      </div>
    `;
    container.appendChild(div);
  });
}

// ── Guardar evento ───────────────────────────
function guardarEvento(e) {
  e.preventDefault();

  const id = eventoActualId || Date.now().toString();

  const evento = {
    id,
    nombre:         document.getElementById('nombre-evento').value.trim(),
    municipio:      document.getElementById('municipio').value.trim(),
    responsable:    document.getElementById('responsable').value.trim(),
    fecha:          document.getElementById('fecha').value,
    lugar:          document.getElementById('lugar').value.trim(),
    objetivo:       document.getElementById('objetivo').value.trim(),
    edadParticipante: document.getElementById('edad-participante').value,
    poblacion:      getCategoriaActual(),
    numParticipantes: document.getElementById('num-participantes').value,
    tipo:           Array.from(document.querySelectorAll('[name="tipo"]:checked')).map(c => c.value),
    formato:        Array.from(document.querySelectorAll('[name="formato"]:checked')).map(c => c.value),
    inicio:         document.getElementById('inicio').value.trim(),
    actividades:    getActividades(),
    sesion: {
      fase1: { duracion: document.getElementById('dur-fase1').value, contenido: document.getElementById('fase1-contenido').value.trim(), objetivo: document.getElementById('fase1-objetivo').value.trim() },
      fase2: { duracion: document.getElementById('dur-fase2').value, contenido: document.getElementById('fase2-contenido').value.trim(), adaptacion: document.getElementById('fase2-adaptacion').value.trim(), objetivo: document.getElementById('fase2-objetivo').value.trim() },
      fase3: { duracion: document.getElementById('dur-fase3').value, contenido: document.getElementById('fase3-contenido').value.trim(), metodologia: document.getElementById('fase3-metodologia').value.trim(), objetivo: document.getElementById('fase3-objetivo').value.trim() },
      fase4: { duracion: document.getElementById('dur-fase4').value, contenido: document.getElementById('fase4-contenido').value.trim(), reflexion: document.getElementById('fase4-reflexion').value.trim() }
    },
    reglas:         document.getElementById('reglas').value.trim(),
    adaptacionesExtra: document.getElementById('adaptaciones-extra').value.trim(),
    materiales:     [...materiales],
    recursosEconomicos: document.getElementById('recursos-economicos').value.trim(),
    recursosHumanos: document.getElementById('recursos-humanos').value.trim(),
    recursosOtros:  document.getElementById('recursos-otros').value.trim(),
    evalParticiparon: document.getElementById('eval-participaron').checked,
    evalIncluidos:  document.getElementById('eval-incluidos').checked,
    evalDisfrute:   document.getElementById('eval-disfrute').checked,
    evalRepetir:    document.getElementById('eval-repetir').checked,
    notasEval:      document.getElementById('notas-evaluacion').value.trim(),
    fechaGuardado:  new Date().toISOString()
  };

  const idx = eventos.findIndex(ev => ev.id === id);
  if (idx >= 0) {
    eventos[idx] = evento;
  } else {
    eventos.push(evento);
  }

  eventoActualId = id;
  guardarEnStorage();
  renderListaEventos();
  mostrarToast('✅ Evento guardado exitosamente', 'success');
}

// ── Cargar evento en formulario ──────────────
function cargarEvento(id) {
  const ev = eventos.find(e => e.id === id);
  if (!ev) return;

  eventoActualId = id;

  document.getElementById('nombre-evento').value     = ev.nombre || '';
  document.getElementById('municipio').value         = ev.municipio || '';
  document.getElementById('responsable').value       = ev.responsable || '';
  document.getElementById('fecha').value             = ev.fecha || '';
  document.getElementById('lugar').value             = ev.lugar || '';
  document.getElementById('objetivo').value          = ev.objetivo || '';
  document.getElementById('num-participantes').value = ev.numParticipantes || '';

  // Edad y detección automática de categoría
  const edadEl = document.getElementById('edad-participante');
  if (edadEl) {
    edadEl.value = ev.edadParticipante || '';
    detectarCategoriaPorEdad(ev.edadParticipante || '');
  }
  document.getElementById('inicio').value            = ev.inicio || '';

  // Fases de sesión
  const s = ev.sesion || {};
  document.getElementById('dur-fase1').value        = s.fase1?.duracion || '';
  document.getElementById('fase1-contenido').value  = s.fase1?.contenido || '';
  document.getElementById('fase1-objetivo').value   = s.fase1?.objetivo || '';
  document.getElementById('dur-fase2').value        = s.fase2?.duracion || '';
  document.getElementById('fase2-contenido').value  = s.fase2?.contenido || '';
  document.getElementById('fase2-adaptacion').value = s.fase2?.adaptacion || '';
  document.getElementById('fase2-objetivo').value   = s.fase2?.objetivo || '';
  document.getElementById('dur-fase3').value        = s.fase3?.duracion || '';
  document.getElementById('fase3-contenido').value  = s.fase3?.contenido || '';
  document.getElementById('fase3-metodologia').value= s.fase3?.metodologia || '';
  document.getElementById('fase3-objetivo').value   = s.fase3?.objetivo || '';
  document.getElementById('dur-fase4').value        = s.fase4?.duracion || '';
  document.getElementById('fase4-contenido').value  = s.fase4?.contenido || '';
  document.getElementById('fase4-reflexion').value  = s.fase4?.reflexion || '';
  calcularTiempoTotal();

  document.getElementById('reglas').value            = ev.reglas || '';
  document.getElementById('adaptaciones-extra').value = ev.adaptacionesExtra || '';
  document.getElementById('recursos-economicos').value = ev.recursosEconomicos || '';
  document.getElementById('recursos-humanos').value  = ev.recursosHumanos || '';
  document.getElementById('recursos-otros').value    = ev.recursosOtros || '';
  document.getElementById('notas-evaluacion').value  = ev.notasEval || '';

  // Checkboxes
  document.querySelectorAll('[name="poblacion"]').forEach(cb => {
    cb.checked = (ev.poblacion || []).includes(cb.value);
  });
  document.querySelectorAll('[name="tipo"]').forEach(cb => {
    cb.checked = (ev.tipo || []).includes(cb.value);
  });
  document.querySelectorAll('[name="formato"]').forEach(cb => {
    cb.checked = (ev.formato || []).includes(cb.value);
  });

  document.getElementById('eval-participaron').checked = ev.evalParticiparon || false;
  document.getElementById('eval-incluidos').checked    = ev.evalIncluidos || false;
  document.getElementById('eval-disfrute').checked     = ev.evalDisfrute || false;
  document.getElementById('eval-repetir').checked      = ev.evalRepetir || false;

  // Materiales
  materiales = [...(ev.materiales || [])];
  renderTags();

  // Actividades
  setActividades(ev.actividades || []);

  actualizarProgreso();
  renderListaEventos();

  // Scroll suave arriba
  window.scrollTo({ top: 0, behavior: 'smooth' });
  mostrarToast(`📂 Cargando: ${ev.nombre}`, 'success');
}

// ── Eliminar evento ──────────────────────────
function eliminarEvento(id, e) {
  e.stopPropagation();
  if (!confirm('¿Eliminar este evento permanentemente?')) return;

  eventos = eventos.filter(ev => ev.id !== id);
  if (eventoActualId === id) {
    limpiarFormulario();
    eventoActualId = null;
  }
  guardarEnStorage();
  renderListaEventos();
  mostrarToast('🗑️ Evento eliminado', 'error');
}

// ── Limpiar formulario ───────────────────────
function nuevoEvento() {
  limpiarFormulario();
  eventoActualId = null;
  renderListaEventos();
  mostrarToast('📝 Nuevo evento iniciado');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function limpiarFormulario() {
  document.getElementById('form-evento').reset();
  // Limpiar detector de edad
  const edadEl = document.getElementById('edad-participante');
  if (edadEl) { edadEl.value = ''; detectarCategoriaPorEdad(''); }
  materiales = [];
  renderTags();
  setActividades([]);
  numActividades = 1;
  eventoActualId = null;
  calcularTiempoTotal();
  actualizarProgreso();
}

// ── Tiempo total de sesión ───────────────────
function calcularTiempoTotal() {
  const ids = ['dur-fase1','dur-fase2','dur-fase3','dur-fase4'];
  const total = ids.reduce((sum, id) => {
    const val = parseInt(document.getElementById(id)?.value || '0');
    return sum + (isNaN(val) ? 0 : val);
  }, 0);
  const el = document.getElementById('tiempo-total-valor');
  if (el) el.textContent = total > 0 ? `${total} min` : '0 min';
}

// ── Render sidebar ───────────────────────────
function renderListaEventos() {
  const lista = document.getElementById('lista-eventos');
  const emptyMsg = document.getElementById('empty-msg');

  if (eventos.length === 0) {
    emptyMsg.style.display = 'block';
    lista.querySelectorAll('.event-card-mini').forEach(el => el.remove());
    return;
  }

  emptyMsg.style.display = 'none';
  lista.querySelectorAll('.event-card-mini').forEach(el => el.remove());

  eventos.slice().reverse().forEach(ev => {
    const card = document.createElement('div');
    card.className = 'event-card-mini' + (ev.id === eventoActualId ? ' active' : '');
    card.innerHTML = `
      <div class="event-mini-name" title="${escHtml(ev.nombre)}">${escHtml(ev.nombre)}</div>
      <div class="event-mini-date">📅 ${formatFecha(ev.fecha)} · 📍 ${escHtml(ev.municipio || '—')}</div>
      <div class="event-mini-actions">
        <button class="btn-mini" onclick="cargarEvento('${ev.id}')">✏️ Editar</button>
        <button class="btn-mini" onclick="imprimirEvento('${ev.id}')">🖨️ Ver</button>
        <button class="btn-mini del" onclick="eliminarEvento('${ev.id}', event)">✕</button>
      </div>
    `;
    lista.appendChild(card);
  });
}

// ── Imprimir / PDF ───────────────────────────
function imprimirFormato() {
  // Generar datos actuales del form sin guardar
  const ev = recogerDatosFormulario();
  mostrarVistaPrevia(ev);
}

function imprimirEvento(id) {
  const ev = eventos.find(e => e.id === id);
  if (ev) mostrarVistaPrevia(ev);
}

function recogerDatosFormulario() {
  return {
    nombre:           document.getElementById('nombre-evento').value.trim() || '(Sin nombre)',
    municipio:        document.getElementById('municipio').value.trim(),
    responsable:      document.getElementById('responsable').value.trim(),
    fecha:            document.getElementById('fecha').value,
    lugar:            document.getElementById('lugar').value.trim(),
    objetivo:         document.getElementById('objetivo').value.trim(),
    poblacion:        Array.from(document.querySelectorAll('[name="poblacion"]:checked')).map(c => c.value),
    numParticipantes: document.getElementById('num-participantes').value,
    tipo:             Array.from(document.querySelectorAll('[name="tipo"]:checked')).map(c => c.value),
    formato:          Array.from(document.querySelectorAll('[name="formato"]:checked')).map(c => c.value),
    inicio:           document.getElementById('inicio').value.trim(),
    actividades:      getActividades(),
    sesion: {
      fase1: { duracion: document.getElementById('dur-fase1').value, contenido: document.getElementById('fase1-contenido').value.trim(), objetivo: document.getElementById('fase1-objetivo').value.trim() },
      fase2: { duracion: document.getElementById('dur-fase2').value, contenido: document.getElementById('fase2-contenido').value.trim(), adaptacion: document.getElementById('fase2-adaptacion').value.trim(), objetivo: document.getElementById('fase2-objetivo').value.trim() },
      fase3: { duracion: document.getElementById('dur-fase3').value, contenido: document.getElementById('fase3-contenido').value.trim(), metodologia: document.getElementById('fase3-metodologia').value.trim(), objetivo: document.getElementById('fase3-objetivo').value.trim() },
      fase4: { duracion: document.getElementById('dur-fase4').value, contenido: document.getElementById('fase4-contenido').value.trim(), reflexion: document.getElementById('fase4-reflexion').value.trim() }
    },
    reglas:           document.getElementById('reglas').value.trim(),
    adaptacionesExtra: document.getElementById('adaptaciones-extra').value.trim(),
    materiales:       [...materiales],
    recursosEconomicos: document.getElementById('recursos-economicos').value.trim(),
    recursosHumanos:  document.getElementById('recursos-humanos').value.trim(),
    recursosOtros:    document.getElementById('recursos-otros').value.trim(),
    evalParticiparon: document.getElementById('eval-participaron').checked,
    evalIncluidos:    document.getElementById('eval-incluidos').checked,
    evalDisfrute:     document.getElementById('eval-disfrute').checked,
    evalRepetir:      document.getElementById('eval-repetir').checked,
    notasEval:        document.getElementById('notas-evaluacion').value.trim(),
  };
}

function mostrarVistaPrevia(ev) {
  const overlay = document.getElementById('print-overlay');
  const content = document.getElementById('print-content');

  const activsList = ev.actividades?.length
    ? ev.actividades.map((a, i) =>
        `<li><strong>Actividad ${i + 1}:</strong> ${escHtml(a.nombre)}${a.descripcion ? ' — ' + escHtml(a.descripcion) : ''}</li>`
      ).join('')
    : '<li>(Sin actividades registradas)</li>';

  const matList = ev.materiales?.length
    ? ev.materiales.map(m => `<li>${escHtml(m)}</li>`).join('')
    : '<li>(No especificados)</li>';

  const evalItems = [];
  if (ev.evalParticiparon) evalItems.push('✅ Participaron todos');
  if (ev.evalIncluidos)    evalItems.push('✅ Se sintieron incluidos');
  if (ev.evalDisfrute)     evalItems.push('✅ Hubo disfrute');
  if (ev.evalRepetir)      evalItems.push('✅ Quieren repetir');

  content.innerHTML = `
    <div style="text-align:center; margin-bottom:24px;">
      <div style="font-size:2rem;">🥋</div>
      <h1 style="font-size:1.3rem; font-weight:800; margin:8px 0 4px;">FORMATO DE DISEÑO DE EVENTO INCLUSIVO</h1>
      <p style="color:#9ba3c8; font-size:0.85rem;">Planeador de Eventos — Generado el ${new Date().toLocaleDateString('es-CO')}</p>
    </div>

    <h2>1. Información General</h2>
    <p><strong>Nombre:</strong> ${escHtml(ev.nombre)}</p>
    <p><strong>Municipio:</strong> ${escHtml(ev.municipio || '—')}</p>
    <p><strong>Responsable(s):</strong> ${escHtml(ev.responsable || '—')}</p>
    <p><strong>Fecha:</strong> ${formatFecha(ev.fecha)}</p>
    <p><strong>Lugar:</strong> ${escHtml(ev.lugar || '—')}</p>

    <h2>2. Objetivo del Evento</h2>
    <p>${escHtml(ev.objetivo || '(No especificado)')}</p>

    <h2>3. Población Participante</h2>
    <p><strong>Edad:</strong> ${ev.edadParticipante || '—'} años</p>
    <p><strong>Categoría:</strong> ${escHtml(ev.poblacion || '(No detectada)')}</p>
    <p><strong>Cantidad aproximada:</strong> ${ev.numParticipantes || '—'} participantes</p>

    <h2>4. Tipo y Formato</h2>
    <p><strong>Tipo:</strong> ${(ev.tipo?.length ? ev.tipo.join(', ') : '(No seleccionado)')}</p>
    <p><strong>Formato:</strong> ${(ev.formato?.length ? ev.formato.join(', ') : '(No seleccionado)')}</p>

    <h2>5. Estructura del Evento</h2>
    <p><strong>Inicio / Protocolo:</strong> ${escHtml(ev.inicio || '—')}</p>
    <ul>${activsList}</ul>

    <h2>5B. Estructura de la Sesión — Cronograma Dinámico</h2>
    ${generarHtmlSesion(ev.sesion)}

    <h2>6. Adaptaciones</h2>
    <p><strong>Reglas:</strong> ${escHtml(ev.reglas || '(No especificadas)')}</p>
    <p><strong>Otras:</strong> ${escHtml(ev.adaptacionesExtra || '(No especificadas)')}</p>

    <h2>7. Materiales Disponibles</h2>
    <ul>${matList}</ul>

    <h2>8. Recursos</h2>
    <p><strong>💰 Económicos:</strong> ${escHtml(ev.recursosEconomicos || '(No especificados)')}</p>
    <p><strong>👷 Humanos:</strong> ${escHtml(ev.recursosHumanos || '(No especificados)')}</p>
    <p><strong>🔧 Otros:</strong> ${escHtml(ev.recursosOtros || '(No especificados)')}</p>

    <h2>9. Evaluación</h2>
    ${evalItems.length ? `<ul>${evalItems.map(i => `<li>${i}</li>`).join('')}</ul>` : '<p>(Sin criterios marcados)</p>'}
    ${ev.notasEval ? `<p><strong>Notas:</strong> ${escHtml(ev.notasEval)}</p>` : ''}
  `;

  overlay.classList.remove('hidden');
}

function generarHtmlSesion(sesion) {
  if (!sesion) return '<p>(Sin cronograma registrado)</p>';
  const { fase1, fase2, fase3, fase4 } = sesion;

  const fila = (label, valor) => valor
    ? `<p style="margin:2px 0"><strong>${label}:</strong> ${escHtml(valor)}</p>` : '';

  const bloque = (emoji, titulo, subtitulo, dur, campos) => `
    <div style="border:1px solid #2a2f4a; border-left:3px solid #6e78ff; border-radius:6px;
                padding:12px 14px; margin-bottom:10px; background:rgba(255,255,255,0.02);">
      <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
        <strong>${emoji} ${titulo}</strong>
        ${dur ? `<span style="color:#f59e0b; font-weight:700;">${dur} min</span>` : ''}
      </div>
      <p style="color:#9ba3c8; font-size:0.8em; margin-bottom:6px; text-transform:uppercase; letter-spacing:0.05em">${subtitulo}</p>
      ${campos}
    </div>`;

  return bloque('🙏', 'Fase 1 — Apertura', 'Protocolo inicial', fase1?.duracion,
    fila('Contenido', fase1?.contenido) + fila('Objetivo', fase1?.objetivo))
    + bloque('⚙️', 'Fase 2 — Desarrollo Técnico', 'Actividad central', fase2?.duracion,
    fila('Movimientos / conceptos', fase2?.contenido) + fila('Adaptación', fase2?.adaptacion) + fila('Objetivo', fase2?.objetivo))
    + bloque('🔍', 'Fase 3 — Profundización', 'Práctica guiada', fase3?.duracion,
    fila('Kata / técnica', fase3?.contenido) + fila('Metodología', fase3?.metodologia) + fila('Objetivo', fase3?.objetivo))
    + bloque('🔄', 'Fase 4 — Cierre', 'Retroalimentación', fase4?.duracion,
    fila('Actividad de cierre', fase4?.contenido) + fila('Pregunta reflexiva', fase4?.reflexion));
}

function cerrarImpresion() {
  document.getElementById('print-overlay').classList.add('hidden');
}

// ── Exportar / Importar JSON ─────────────────
function exportarJSON() {
  if (eventos.length === 0) {
    mostrarToast('No hay eventos para exportar', 'error');
    return;
  }
  const blob = new Blob([JSON.stringify(eventos, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `eventos_inclusivos_${Date.now()}.json`;
  a.click();
  URL.revokeObjectURL(url);
  mostrarToast('⬇️ Exportado exitosamente', 'success');
}

function importarJSON(event) {
  const file = event.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = (e) => {
    try {
      const data = JSON.parse(e.target.result);
      if (!Array.isArray(data)) throw new Error('Formato inválido');

      const nuevos = data.filter(ev => ev.id && ev.nombre);
      const ids = new Set(eventos.map(e => e.id));
      let importados = 0;

      nuevos.forEach(ev => {
        if (!ids.has(ev.id)) {
          eventos.push(ev);
          importados++;
        }
      });

      guardarEnStorage();
      renderListaEventos();
      mostrarToast(`✅ ${importados} evento(s) importado(s)`, 'success');
    } catch {
      mostrarToast('❌ Archivo inválido', 'error');
    }
  };
  reader.readAsText(file);
  event.target.value = '';
}

// ── localStorage ─────────────────────────────
function guardarEnStorage() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(eventos));
  } catch (e) {
    console.warn('No se pudo guardar en localStorage:', e);
  }
}

function cargarDesdeStorage() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) eventos = JSON.parse(raw);
  } catch {
    eventos = [];
  }
}

// ── Toast ─────────────────────────────────────
let toastTimer = null;
function mostrarToast(msg, tipo = '') {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.className = 'toast' + (tipo ? ' ' + tipo : '') + ' show';

  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.remove('show');
  }, 2800);
}

// ── Utilidades ────────────────────────────────
function escHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatFecha(fecha) {
  if (!fecha) return '—';
  const [y, m, d] = fecha.split('-');
  const meses = ['','Enero','Febrero','Marzo','Abril','Mayo','Junio',
                  'Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];
  return `${parseInt(d)} de ${meses[parseInt(m)]} de ${y}`;
}
