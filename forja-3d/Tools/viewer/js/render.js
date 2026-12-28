/* Página de um modelo só: serve as capturas sem janela e o HTML exportado. A tela de trabalho é o painel da Forja. */
let sceneSetup, parser = null, refPlane, animationPlayer = null, currentLoadedAsset = null, currentModelData = null, currentBbox = null;
const params = new URLSearchParams(location.search), options = window.__VIEWER_OPTIONS__ || {};
window.__VIEWER_READY__ = false;

function setView(view) {
    sceneSetup.setViewPreset(view === 'side' ? 'right' : view, currentBbox);
    const camera = params.get('cam_type');
    if (camera) sceneSetup.setCameraType({ ortho: 'orthographic', persp: 'perspective' }[camera] || camera);
    refPlane.setView(view);
}
function syncTransport() {
    if (!animationPlayer) return;
    const scrub = document.getElementById('scrub');
    scrub.max = animationPlayer.length || 0; scrub.value = animationPlayer.time;
    document.getElementById('time').textContent = `${animationPlayer.time.toFixed(2)} s`;
    document.getElementById('play').textContent = animationPlayer.playing ? 'Pausar' : 'Tocar';
}
function selectAnimation(name) { animationPlayer?.select(name); syncTransport(); }
function seekAnimation(time) { animationPlayer?.seek(Number(time)); syncTransport(); }

function setTransport() {
    const names = animationPlayer.names || [], clip = document.getElementById('clip'), scrub = document.getElementById('scrub');
    if (!names.length) return;
    animationPlayer.select(names[0]);
    // Na captura só o modelo aparece.
    if (params.get('capture') === '1') return;
    document.getElementById('transport').hidden = false;
    clip.replaceChildren(...names.map(name => new Option(name, name)));
    clip.onchange = () => { const playing = animationPlayer.playing; selectAnimation(clip.value); if (playing) animationPlayer.play(); };
    scrub.oninput = () => { animationPlayer.pause(); seekAnimation(scrub.value); };
    document.getElementById('play').onclick = () => { if (animationPlayer.playing) animationPlayer.pause(); else animationPlayer.play(); };
    syncTransport();
}

async function init() {
    try {
        sceneSetup = new SceneSetup(document.getElementById('canvas-container'));
        refPlane = new ReferencePlane(sceneSetup.scene);
        if (params.get('transparent') === '1') {
            sceneSetup.scene.background = null;
            document.body.style.background = document.documentElement.style.background = 'transparent';
        }
        let data = window.__EMBEDDED_BBMODEL__;
        if (!data) {
            const url = params.get('model');
            if (!url) throw new Error('Nenhum modelo foi informado.');
            const response = await fetch(url, { cache: 'no-store' });
            if (!response.ok) throw new Error(`Model request failed: HTTP ${response.status}`);
            data = await response.json();
        }
        currentLoadedAsset = await loadAssetObject({ kind: 'bbmodel', modelData: data, textureData: window.__EMBEDDED_TEXTURE__ || params.get('texture') }, {
            wireframe: params.get('wireframe') === '1' || Boolean(options.wireframe),
            shading: params.get('shading') !== '0' && options.shading !== false,
            textureFilter: params.get('filter') || options.filter || 'nearest',
            onTime: syncTransport
        });
        currentModelData = data; parser = currentLoadedAsset.parser; animationPlayer = currentLoadedAsset.clips; currentBbox = currentLoadedAsset.bbox;
        sceneSetup.modelGroup.add(currentLoadedAsset.object);
        ForgeRender.setOutput(sceneSetup.renderer, 'bbmodel');
        sceneSetup.fitToBbox(currentBbox);
        setTransport();
        const orbit = params.get('orbit');
        setView(orbit ? `orbit:${orbit}` : params.get('view') || options.view || 'iso');
        if (parser.textureErrors?.length) document.getElementById('message').textContent = `Modelo aberto sem ${parser.textureErrors.length} textura(s).`;
        const reference = window.__EMBEDDED_REFERENCE__ || params.get('reference');
        if (reference) {
            await refPlane.load(reference);
            refPlane.setScale(Number(params.get('ref_scale') || 1));
            refPlane.setOffset((params.get('ref_offset') || '0,0,0').split(',').map(Number));
            refPlane.setMode(params.get('ref_mode') || 'backdrop');
            refPlane.setOpacity(Number(params.get('ref_opacity') || .5));
            refPlane.update(currentBbox);
        }
        ForgeSession.status('ready');
    } catch (error) {
        document.getElementById('message').textContent = error.message;
        ForgeSession.status('error', error.message);
        console.error(error);
    }
}
window.addEventListener('DOMContentLoaded', init);
