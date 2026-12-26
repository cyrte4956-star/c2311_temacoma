(() => {
const TILT = { 1: 'Поворот ламелей', 2: 'Поворот ламелей', 4: 'Зсув смуг День-Ніч' };
window.createViewer = (box, id, color) => {
    box.innerHTML = `<div class="v3d-stage" aria-label="3D-модель, потягніть, щоб обертати"></div>
    <div class="v3d-controls">
        <button type="button" data-o="100">Відкрити</button>
        <button type="button" data-o="0">Закрити</button>
        <label>Відкриття<input type="range" class="v-open" min="0" max="100" value="0"></label>
        ${TILT[id] ? `<label>${TILT[id]}<input type="range" class="v-tilt" min="0" max="100" value="25"></label>` : ''}
    </div><p class="v3d-hint">Потягніть модель мишею або пальцем, щоб покрутити</p>`;
    const stage = box.querySelector('.v3d-stage');
    let renderer;
    try { renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true }); }
    catch (e) {
        stage.textContent = '3D-перегляд недоступний на цьому пристрої';
        box.querySelector('.v3d-controls').remove();
        return { setColor() {} };
    }
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    stage.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(35, 1, .1, 100);
    const world = new THREE.Group();
    scene.add(world, new THREE.HemisphereLight(0xfff4dd, 0x222233, .75));
    [[0xffe2b0, .7, 3, 4, 5], [0xaabbff, .25, -4, 1, 3], [0xc9a85c, .8, -2, 3, -4]].forEach(([c, i, x, y, z]) => {
        const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); scene.add(l);
    });
    const metal = id === 1;
    const mat = new THREE.MeshStandardMaterial({ color, metalness: metal ? .45 : .02, roughness: metal ? .35 : .85, side: THREE.DoubleSide });
    const gold = new THREE.MeshStandardMaterial({ color: 0xc9a85c, metalness: .8, roughness: .3 });
    const frame = new THREE.MeshStandardMaterial({ color: 0x1c1a16, metalness: .3, roughness: .5 });
    const cube = new THREE.BoxGeometry(1, 1, 1);
    const add = (m, w, h, d, x = 0, y = 0, z = 0, parent = world) => {
        const o = new THREE.Mesh(cube, m);
        o.scale.set(w, h, d); o.position.set(x, y, z); parent.add(o); return o;
    };
    // вікно
    add(new THREE.MeshBasicMaterial({ color: 0x8d7d5c }), 3.2, 3.8, .02, 0, 0, -.35);
    [-1.65, 0, 1.65].forEach(x => add(frame, .1, 3.9, .12, x, 0, -.28));
    [-1.95, 1.95].forEach(y => add(frame, 3.4, .1, .12, 0, y, -.28));

    let update;
    const top = 1.8, H = 3.6, W = 3;
    if (id === 1) {                       // горизонтальні
        add(gold, 3.15, .14, .22, 0, top + .07);
        const slats = Array.from({ length: 28 }, () => add(mat, W, .015, .15));
        const bar = add(gold, W, .08, .17);
        const cords = [-1, 1].map(x => add(gold, .012, 1, .012, x, 0, .09));
        update = (o, t) => {
            const gap = (H / 28) * (1 - o) + .018 * o;
            slats.forEach((s, i) => { s.position.y = top - (i + .7) * gap; s.rotation.x = t * 1.5 * (1 - o); });
            const end = top - 28.7 * gap; bar.position.y = end;
            cords.forEach(c => { c.scale.y = top - end; c.position.y = (top + end) / 2; });
        };
    } else if (id === 2) {                // вертикальні
        add(gold, 3.15, .12, .2, 0, top + .06);
        const slats = Array.from({ length: 16 }, () => add(mat, .2, H, .012));
        update = (o, t) => slats.forEach((s, i) => {
            s.position.set(-1.4 + i * ((2.8 / 15) * (1 - o) + .035 * o), 0, 0);
            s.rotation.y = t * 1.5 * (1 - o) + o * 1.45;
        });
    } else if (id === 5 || id === 6) {    // римські та плісе
        const n = id === 5 ? 6 : 30;
        add(gold, 3.15, .14, .2, 0, top + .07);
        const parts = Array.from({ length: n }, () => add(mat, W, 1, .02));
        const bar = add(gold, W, .06, .09);
        update = o => {
            const full = H / n, h = full * (1 - o) + (id === 5 ? .06 : .018) * o;
            const depth = id === 6 ? .07 : .04 + .2 * o;
            const len = id === 5 ? full : .13;
            parts.forEach((p, i) => {
                const dir = id === 6 && i % 2 ? -1 : 1;
                const a = Math.acos(Math.min(1, h / len));
                p.scale.y = id === 5 ? Math.hypot(h, depth) : len;
                p.rotation.x = dir * (id === 5 ? -Math.atan2(depth, h) : a);
                p.position.set(0, top - (i + .5) * h, id === 5 ? depth / 2 : 0);
            });
            bar.position.y = top - n * h - .03;
        };
    } else if (id === 11) {               // москітна сітка
        const door = new THREE.Group(); door.position.set(-1.5, 0, .05); world.add(door);
        [0, 3].forEach(x => add(mat, .12, H, .09, x, 0, 0, door));
        [-1.8, 0, 1.8].forEach(y => add(mat, 3.12, y ? .12 : .06, .09, 1.5, y, 0, door));
        const net = new THREE.MeshBasicMaterial({ color: 0x222222, transparent: true, opacity: .55 });
        for (let x = .08; x < 3; x += .08) add(net, .007, H, .004, x, 0, 0, door);
        for (let y = -1.72; y < 1.8; y += .08) add(net, W, .007, .004, 1.5, y, 0, door);
        add(gold, .05, .3, .08, 2.86, .2, .08, door);
        update = o => { door.rotation.y = -o * 1.9; };
    } else {                              // ролети та День-Ніч
        const tube = new THREE.Mesh(new THREE.CylinderGeometry(.13, .13, 3.1, 32), gold);
        tube.rotation.z = Math.PI / 2; tube.position.y = top + .08; world.add(tube);
        const bar = add(gold, W + .04, .09, .09);
        if (id === 4) {
            const sheer = mat.clone(); sheer.transparent = true; sheer.opacity = .22;
            const layers = [-.04, .05].map(z => Array.from({ length: 30 }, (_, i) => add(i % 2 ? sheer : mat, W, .12, .008, 0, 0, z)));
            box.sheer = sheer;
            update = (o, t) => {
                const len = H * (1 - o * .92);
                layers.forEach((strips, k) => strips.forEach((s, i) => {
                    const y0 = i * .12 + (k ? t * .12 : 0), h = Math.max(0, Math.min(.12, len - y0));
                    s.visible = h > 0; s.scale.y = h; s.position.y = top - y0 - h / 2;
                }));
                bar.position.y = top - len;
            };
        } else {
            const sheet = add(mat, W, 1, .015, 0, 0, .1);
            update = o => {
                const len = H * (1 - o * .92);
                sheet.scale.y = len; sheet.position.y = top - len / 2;
                bar.position.set(0, top - len, .1);
            };
        }
    }

    const openInput = box.querySelector('.v-open'), tiltInput = box.querySelector('.v-tilt');
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let goal = 0, open = 0, ry = -.35, rx = .08, drag = null, visible = true, frameId;
    openInput.oninput = () => { goal = openInput.value / 100; };
    box.querySelectorAll('[data-o]').forEach(b => b.onclick = () => { openInput.value = b.dataset.o; openInput.oninput(); });
    const el = renderer.domElement;
    el.onpointerdown = e => { drag = [e.clientX, e.clientY]; el.setPointerCapture(e.pointerId); };
    el.onpointerup = el.onpointercancel = () => { drag = null; };
    el.onpointermove = e => {
        if (!drag) return;
        ry += (e.clientX - drag[0]) * .008;
        rx = Math.max(-.5, Math.min(.6, rx + (e.clientY - drag[1]) * .005));
        drag = [e.clientX, e.clientY];
    };
    const watcher = new IntersectionObserver(([en]) => { visible = en.isIntersecting; });
    watcher.observe(stage);
    let w = 0, h = 0;
    (function loop(time = 0) {
        if (!stage.isConnected) {          // модель прибрали зі сторінки
            cancelAnimationFrame(frameId); watcher.disconnect();
            renderer.dispose(); renderer.forceContextLoss(); return;
        }
        frameId = requestAnimationFrame(loop);
        if (!visible || !stage.clientWidth) return;
        if (w !== stage.clientWidth || h !== stage.clientHeight) {
            w = stage.clientWidth; h = stage.clientHeight;
            renderer.setSize(w, h);
            camera.aspect = w / h;
            camera.position.z = 7.2 / Math.min(1, camera.aspect * 1.05);
            camera.updateProjectionMatrix();
        }
        open += (goal - open) * .07;
        update(open, tiltInput ? tiltInput.value / 100 : 0);
        world.rotation.set(rx, ry + (calm || drag ? 0 : Math.sin(time / 2200) * .08), 0);
        renderer.render(scene, camera);
    })();
    return { setColor(c) { mat.color.set(c); box.sheer?.color.set(c); } };
};
})();
