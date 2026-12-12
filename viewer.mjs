import { filterEntries, categoryNames } from './catalog-filters.mjs';

const models = [
  {
    id: 'meshy-female',
    name: 'Nữ · Meshy 7.5',
    poster: '/art/work/meshy-characters/female/raw/thumbnail.png',
    description: 'Meshy 7.5 · 1,70 m · Đã mở lòng váy, thêm lót, chân & giày · Chưa gắn rig',
    category: 'characters',
    source: 'meshy',
    rigged: false,
    animated: false,
    variants: [
      { id: 'tpose', label: 'T-pose', url: '/art/work/meshy-characters/female/female-fixed.glb', animated: false },
    ],
  },
  {
    id: 'meshy-male',
    name: 'Nam · Meshy 7.5 (Mixamo)',
    poster: '/art/work/meshy-characters/male/raw/thumbnail.png',
    description: 'Meshy 7.5 · Rig Mixamo 1,75 m (42 xương)',
    category: 'characters',
    source: 'meshy',
    rigged: true,
    animated: true,
    variants: [
      { id: 'tpose', label: 'T-pose · Rig', url: '/art/work/meshy-characters/male/rigged/meshy-55b1183c.glb', animated: false },
      { id: 'walk', label: 'Đi bộ', url: '/art/work/meshy-characters/male/rigged/meshy-55b1183c-walking.glb', animated: true, default: true },
      { id: 'run', label: 'Chạy bộ', url: '/art/work/meshy-characters/male/rigged/meshy-55b1183c-running.glb', animated: true },
    ],
  },
];

let catalogue = { sizes: {} };
let catalogueError = '';
try {
  const response = await fetch('/source-catalog.json', { cache: 'no-store' });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  catalogue = await response.json();
} catch {
  catalogueError = 'Chưa tải được thông tin dung lượng GLB. Chạy npm run catalog rồi tải lại trang.';
}

const defaultVariant = model => model.variants.find(v => v.default) || model.variants[0];
const entries = models.map(model => {
  const primary = defaultVariant(model);
  return {
    model,
    id: model.id,
    name: model.name,
    filename: primary.url.split('/').pop(),
    category: model.category,
    source: model.source,
    bytes: catalogue.sizes?.[primary.url],
    animated: model.animated,
    rigged: model.rigged,
  };
});

const $ = id => document.getElementById(id);
const viewer = $('viewer');
let selected;
let activeVariant;

const variantsBar = document.createElement('div');
variantsBar.className = 'variants';
variantsBar.setAttribute('role', 'group');
variantsBar.setAttribute('aria-label', 'Phiên bản nhân vật');
document.querySelector('.stage').append(variantsBar);

const playback = document.createElement('button');
playback.textContent = 'Tạm dừng';
playback.hidden = true;
playback.onclick = () => {
  if (viewer.paused) { viewer.play(); playback.textContent = 'Tạm dừng'; }
  else { viewer.pause(); playback.textContent = 'Phát'; }
};
document.querySelector('.tools').prepend(playback);

const viewControls = document.createElement('div');
viewControls.className = 'view-controls';
viewControls.setAttribute('role', 'group');
viewControls.setAttribute('aria-label', 'Góc nhìn 360 độ');
for (const [label, angle] of [['Trước', 0], ['Bên phải', 90], ['Sau', 180], ['Bên trái', 270]]) {
  const button = document.createElement('button');
  button.textContent = label;
  button.dataset.angle = angle;
  button.setAttribute('aria-pressed', String(angle === 0));
  button.onclick = () => {
    viewer.autoRotate = false;
    viewer.resetTurntableRotation();
    syncRotationButton();
    const orbit = viewer.getCameraOrbit();
    viewer.cameraOrbit = `${angle}deg 80deg ${orbit.radius}m`;
    viewControls.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
    $('status').textContent = `Góc nhìn ${label.toLocaleLowerCase('vi')}`;
  };
  viewControls.append(button);
}
document.querySelector('.hint').before(viewControls);

function renderVariants(model) {
  variantsBar.replaceChildren();
  variantsBar.hidden = model.variants.length <= 1;
  for (const variant of model.variants) {
    const button = document.createElement('button');
    button.textContent = variant.label;
    button.setAttribute('aria-pressed', String(activeVariant.id === variant.id));
    button.onclick = () => select(model, variant);
    variantsBar.append(button);
  }
}

function select(model, variant = defaultVariant(model)) {
  selected = model;
  activeVariant = variant;
  const alreadyLoaded = viewer.getAttribute('src') === variant.url && viewer.loaded;
  renderVariants(model);
  $('name').textContent = $('current').textContent = model.name;
  $('details').textContent = model.variants.length > 1 ? `${model.description} · ${variant.label}` : model.description;
  playback.hidden = !variant.animated;
  playback.textContent = 'Tạm dừng';
  viewer.autoplay = variant.animated;
  if (!variant.animated) viewer.pause?.();
  $('error').hidden = true;
  $('progress').hidden = alreadyLoaded;
  $('status').textContent = alreadyLoaded ? `Đã tải ${model.name}` : `Đang tải ${model.name}`;
  viewer.alt = `Model 3D nhân vật ${model.name}`;
  if (model.poster) viewer.poster = model.poster; else viewer.removeAttribute('poster');
  viewer.src = variant.url;
  if (alreadyLoaded && variant.animated) viewer.play();
  resetView();
  $('download').href = variant.url;
  $('download').download = variant.url.split('/').pop();
  document.querySelectorAll('.card').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.id === model.id)));
  history.replaceState(null, '', `#${model.id}`);
}

function formatBytes(bytes) {
  return `${(bytes / 1048576).toLocaleString('vi', { maximumFractionDigits: 1 })} MiB`;
}

function render() {
  $('characters').replaceChildren();
  const results = filterEntries(entries, {
    query: $('search').value,
    category: $('filter-category').value,
    source: $('filter-source').value,
    state: $('filter-state').value,
    sort: $('filter-sort').value,
  });
  for (const entry of results) {
    const { model } = entry;
    const button = document.createElement('button');
    button.className = 'card';
    button.dataset.id = model.id;
    button.setAttribute('aria-pressed', String(selected?.id === model.id));
    const img = document.createElement('img');
    img.src = model.poster;
    img.alt = '';
    img.loading = 'lazy';
    const text = document.createElement('span');
    const title = document.createElement('strong');
    title.textContent = model.name;
    const sub = document.createElement('small');
    sub.textContent = `Meshy · ${entry.animated ? 'Animation' : entry.rigged ? 'Có rig' : 'Tĩnh'}${entry.bytes ? ' · ' + formatBytes(entry.bytes) : ''}`;
    button.title = entry.filename;
    text.append(title, sub);
    button.append(img, text);
    button.onclick = () => select(model);
    $('characters').append(button);
  }
  $('empty').hidden = $('characters').children.length > 0;
  $('result-count').textContent = `${results.length} / ${entries.length} model`;
}

function syncRotationButton() {
  $('rotate').setAttribute('aria-pressed', String(viewer.autoRotate));
  $('rotate').textContent = viewer.autoRotate ? 'Dừng xoay' : 'Xoay 360°';
  if (viewer.autoRotate) viewControls.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', 'false'));
}

function resetView() {
  viewer.resetTurntableRotation();
  viewer.fieldOfView = '30deg';
  viewer.cameraOrbit = '0deg 80deg auto';
  viewer.cameraTarget = 'auto auto auto';
}

for (const category of [...new Set(entries.map(e => e.category))]) {
  const option = document.createElement('option');
  option.value = category;
  option.textContent = categoryNames[category] || category;
  $('filter-category').append(option);
}
for (const id of ['filter-category', 'filter-source', 'filter-state', 'filter-sort']) $(id).onchange = render;
$('search').oninput = render;
$('clear-filters').onclick = () => {
  $('search').value = '';
  for (const id of ['filter-category', 'filter-source', 'filter-state']) $(id).value = '';
  $('filter-sort').value = 'default';
  render();
};
if (catalogueError) { $('catalog-notice').hidden = false; $('catalog-notice').textContent = catalogueError; }

viewer.addEventListener('camera-change', () => {
  const angle = (((viewer.getCameraOrbit().theta - viewer.turntableRotation) * 180 / Math.PI) % 360 + 360) % 360;
  viewControls.querySelectorAll('button').forEach(button => {
    const delta = Math.abs(angle - Number(button.dataset.angle));
    button.setAttribute('aria-pressed', String(!viewer.autoRotate && Math.min(delta, 360 - delta) < 3));
  });
});
$('rotate').onclick = () => { viewer.autoRotate = !viewer.autoRotate; syncRotationButton(); };
syncRotationButton();
$('reset').onclick = resetView;
$('theme').onclick = () => { const dark = document.body.classList.toggle('dark'); $('theme').textContent = dark ? 'Nền sáng' : 'Nền tối'; };
$('retry').onclick = () => { viewer.src = ''; select(selected, activeVariant); };

viewer.addEventListener('load', () => {
  $('progress').hidden = true;
  $('error').hidden = true;
  $('status').textContent = `Đã tải ${selected.name}`;
  if (activeVariant?.animated && viewer.availableAnimations?.length) {
    viewer.animationName = viewer.availableAnimations[0];
    viewer.play();
  }
});
viewer.addEventListener('error', () => {
  $('progress').hidden = true;
  $('error').hidden = false;
  $('status').textContent = 'Không tải được nhân vật';
});

render();
select(models.find(m => m.id === location.hash.slice(1)) || models[0]);
document.querySelector('aside footer').textContent = `${models.length} nhân vật Meshy · Chỉ tải model được chọn`;
setTimeout(() => {
  if (!customElements.get('model-viewer')) {
    $('progress').hidden = true;
    $('error').hidden = false;
    $('status').textContent = 'Thiếu trình xem 3D. Hãy chạy npm install rồi tải lại trang.';
  }
}, 15000);
