const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const directory = join(__dirname, '../../custom_components/bps/frontend');

function cardFixture() {
    const classes = new Map();
    const sandbox = vm.createContext({URL, HTMLElement: class {}, console,
        window: {location: new URL('https://ha.invalid/dashboard')},
        customElements: {define: (name, type) => classes.set(name, type)}});
    vm.runInContext(readFileSync(join(directory, 'bps-map-card.js'), 'utf8')
        .replace("const bpsOutdoorReady = import('./outdoor.js');", 'const bpsOutdoorReady = Promise.resolve();'), sandbox);
    const card = Object.create(classes.get('bps-map-card').prototype);
    card._runGeneration = 1;
    return card;
}

test('card keeps legacy, explicit and auto-discovered map configurations working', async () => {
    const card = cardFixture();
    for (const image of ['/local/bps_maps/Main%20Floor.png', 'https://ha.invalid/local/bps_maps/Main%20Floor.png']) {
        card._config = {image};
        assert.equal(await card._resolveMapUrl('Main Floor'), '/api/bps/map/Main%20Floor.png');
    }
    card._config = {map_file: 'Main Floor.png'};
    assert.equal(await card._resolveMapUrl('Main Floor'), '/api/bps/map/Main%20Floor.png');
    card._config = {};
    card._apiFetch = async path => {
        assert.equal(path, '/api/bps/maps');
        return {ok: true, json: async () => ['Main Floor.png']};
    };
    assert.equal(await card._resolveMapUrl('Main Floor'), '/api/bps/map/Main%20Floor.png');
});

test('card authenticates only the same-origin map and releases its object URL', async () => {
    const card = cardFixture();
    const protectedCalls = [];
    const decoded = [];
    card._apiFetch = async (path, options) => {
        protectedCalls.push([path, options.redirect]);
        return {ok: true, blob: async () => new Blob(['fixture'])};
    };
    card._decodeFloorImage = async source => {
        decoded.push(source);
        if (source.startsWith('blob:')) assert.equal(await (await fetch(source)).text(), 'fixture');
    };

    await card._loadFloorImage('/api/bps/map/Floor.png', 1);
    assert.deepEqual(protectedCalls, [['/api/bps/map/Floor.png', 'error']]);
    await assert.rejects(fetch(decoded[0]));  // the decoded image no longer needs its URL
    await card._loadFloorImage('https://images.invalid/api/bps/map/Floor.png', 1);
    assert.equal(protectedCalls.length, 1);
    assert.equal(decoded[1], 'https://images.invalid/api/bps/map/Floor.png');
});

function deferred() {
    let resolve;
    const promise = new Promise(r => { resolve = r; });
    return {promise, resolve};
}

function panelFixture() {
    const source = readFileSync(join(directory, 'script.js'), 'utf8');
    const section = source.slice(source.indexOf('    let mapLoadGeneration = 0;'),
        source.indexOf("    mapSelector.addEventListener('change'"));
    const fetched = {}, decoded = {}, released = [], messages = [], draws = [], edits = [], history = [];
    class Image {
        decode() {
            const floor = this.src.slice(5);
            decoded[floor] = deferred();
            return decoded[floor].promise;
        }
    }
    const sandbox = vm.createContext({
        Image, URL: {createObjectURL: floor => 'blob:' + floor, revokeObjectURL: url => released.push(url)},
        bpsFetch: path => {
            const floor = decodeURIComponent(path.split('/').at(-1));
            fetched[floor] = deferred();
            return fetched[floor].promise;
        },
        console: {error() {}}, bpsToast: msg => messages.push(msg),
        mapSelector: {value: '', options: ['A.png', 'B.png'].map(value => ({value}))},
        mapname: {}, SelMapName: '', imgfilename: '', img: null, hoveredReceiver: null, new_floor: true,
        zonePoints: [], selectedVertex: null, draggingZone: false, editTarget: null, canvas: {},
        removeListeners: () => edits.push('reset'), buttonreset() {},
        removeExtension: value => value.split('.')[0],
        setupCanvasWithImage: image => draws.push(image.src),
        drawElements() {}, historyAfterFloorChange: () => history.push(sandbox.SelMapName),
    });
    vm.runInContext(section, sandbox);
    const select = floor => {
        sandbox.mapSelector.value = floor;
        return sandbox.selectExistingMap(floor);
    };
    const tick = () => new Promise(resolve => setImmediate(resolve));
    const deliver = async floor => {
        fetched[floor].resolve({ok: true, blob: async () => floor});
        await tick();
    };
    return {select, deliver, decoded, fetched, released, messages, draws, edits, history, sandbox};
}

for (const order of ['fetch completes late', 'decode completes late', 'stale fetch fails']) {
    test('panel ignores an old selection when its ' + order, async () => {
        const f = panelFixture();
        const a = f.select('A.png');
        if (order === 'decode completes late') await f.deliver('A.png');
        const b = f.select('B.png');
        await f.deliver('B.png');
        f.decoded['B.png'].resolve();
        await b;
        if (order === 'stale fetch fails') {
            f.fetched['A.png'].resolve({ok: false, status: 404});
        } else {
            if (order === 'fetch completes late') await f.deliver('A.png');
            f.decoded['A.png'].resolve();
        }
        await a;

        assert.equal(f.sandbox.mapSelector.value, 'B.png');
        assert.equal(f.sandbox.imgfilename, 'B.png');
        assert.equal(f.sandbox.SelMapName, 'B');
        assert.equal(f.sandbox.mapname.value, 'B');
        assert.deepEqual(f.draws, ['blob:B.png']);
        assert.deepEqual(f.edits, ['reset']);
        assert.deepEqual(f.history, ['B']);
        assert.deepEqual(f.messages, []);
        assert.deepEqual(f.released, order === 'stale fetch fails' ? ['blob:B.png'] : ['blob:B.png', 'blob:A.png']);
    });
}
