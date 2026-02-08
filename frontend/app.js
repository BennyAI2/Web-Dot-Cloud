const apiUrl = ''; // Relative path since backend serves frontend

// UI Elements
const startUrlInput = document.getElementById('start-url');
const durationSelect = document.getElementById('duration-select');
const scanBtn = document.getElementById('scan-btn');
const statusMsg = document.getElementById('status-msg');
const nodeInfo = document.getElementById('node-info');

// Graph State
let Graph;
let graphData = { nodes: [], links: [] };

// Initialize Graph
function initGraph() {
    const elem = document.getElementById('3d-graph');

    Graph = ForceGraph3D()(elem)
        .graphData(graphData)
        .nodeLabel('title')
        .nodeColor(node => node.is_source ? '#ff0055' : '#00d2ff')
        .linkColor(() => 'rgba(255, 255, 255, 0.2)')
        .nodeRelSize(4)
        .onNodeHover(node => {
            elem.style.cursor = node ? 'pointer' : null;
            nodeInfo.textContent = node ? `Selected: ${node.id}` : 'Hover over a node';
        })
        .onNodeClick(node => {
            focusOnNode(node);
        });

    // Custom Control Mapping
    // 3d-force-graph uses three.js and OrbitControls internally.
    // We need to access the controls object to change buttons.
    // The controls are exposed via Graph.controls()

    const controls = Graph.controls();
    if (controls) {
        // Standard OrbitControls mapping: 
        // DO NOT import THREE here, assume it's available or we interact with properties directly.
        // MOUSE.LEFT = 0, MOUSE.MIDDLE = 1, MOUSE.RIGHT = 2

        // We want:
        // Right-Click (2) -> Rotate (ROTATE is usually 0)
        // Middle-Click (1) -> Pan (PAN is usually 2)
        // Scroll -> Zoom (handled by OrbitControls default)

        // We need to swap the mouse buttons.
        // Since we can't easily access the THREE.MOUSE enum without importing THREE,
        // we rely on the numeric values: ROTATE=0, DOLLY=1, PAN=2. 
        // Actually, OrbitControls.mouseButtons object maps button to action.
        // controls.mouseButtons = { LEFT: MOUSE.ROTATE, MIDDLE: MOUSE.DOLLY, RIGHT: MOUSE.PAN }

        // Wait, three.js OrbitControls default is:
        // LEFT: ROTATE
        // MIDDLE: DOLLY (Zoom) or PAN depending on version? Usually DOLLY is wheel, Middle click is DOLLY or PAN.
        // RIGHT: PAN

        // We want:
        // RIGHT -> ROTATE
        // MIDDLE -> PAN

        // Let's try to override if we can access the underlying object properties.
        // Note: force-graph might re-instantiate controls.

        // The library exposes `controls()` which returns the OrbitControls instance.
        // We need to set literal values if we don't have the Enum.
        // 0 = ROTATE, 1 = DOLLY, 2 = PAN.

        controls.mouseButtons = {
            LEFT: null, // Disable left drag or maybe for selection? 
            // Actually let's keeps LEFT for something? Or just disable rotation on left.
            // User said: "hold right lick to rotate"
            // So LEFT shouldn't rotate. Maybe LEFT is just for clicking nodes (handled by onNodeClick).
            MIDDLE: 2,   // PAN
            RIGHT: 0     // ROTATE
        };

        // Make sure to update if needed, though usually automatic.
    }
}

// Fetch Graph Data
async function fetchGraphData() {
    try {
        const response = await fetch(`${apiUrl}/graph`);
        const data = await response.json();

        // Merge or replace? For simplicity, we replace data object but force-graph handles diffing ideally.
        // To avoid re-simulation from scratch every time, we might want to check diffs, 
        // but 3d-force-graph is good at maintaining positions if ids match.

        // We need to ensure we don't break existing physics too much.
        // If we just set graphData, it refreshes.

        const currentNodes = new Set(graphData.nodes.map(n => n.id));
        const newNodes = data.nodes.filter(n => !currentNodes.has(n.id));

        if (newNodes.length > 0 || data.links.length > graphData.links.length) {
            graphData = data;
            Graph.graphData(graphData);
            statusMsg.textContent = `Loaded ${data.nodes.length} nodes and ${data.links.length} links.`;
        }

    } catch (e) {
        console.error("Error fetching graph:", e);
    }
}

// Scan Functionality
async function startScan() {
    const url = startUrlInput.value;
    const duration = parseInt(durationSelect.value);

    if (!url) {
        alert("Please enter a starting URL");
        return;
    }

    scanBtn.disabled = true;
    scanBtn.textContent = "Scanning...";
    statusMsg.textContent = "Crawler started...";

    try {
        const response = await fetch(`${apiUrl}/crawl`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url, duration })
        });

        if (response.ok) {
            statusMsg.textContent = `Scanning for ${duration}s...`;

            // Poll for updates while scanning
            let elapsed = 0;
            const interval = setInterval(async () => {
                elapsed += 2;
                await fetchGraphData();
                if (elapsed >= duration) {
                    clearInterval(interval);
                    scanBtn.disabled = false;
                    scanBtn.textContent = "Scan More";
                    statusMsg.textContent = "Scan finished. Ready for more.";
                }
            }, 2000); // Poll every 2s

        } else {
            statusMsg.textContent = "Error starting scan.";
            scanBtn.disabled = false;
            scanBtn.textContent = "Start Scan";
        }
    } catch (e) {
        console.error("Scan error:", e);
        statusMsg.textContent = "Connection error.";
        scanBtn.disabled = false;
        scanBtn.textContent = "Start Scan";
    }
}

// Event Listeners
scanBtn.addEventListener('click', startScan);

const clearBtn = document.getElementById('clear-btn');
const toggleLinks = document.getElementById('toggle-links');

clearBtn.addEventListener('click', async () => {
    if (!confirm("Are you sure you want to clear all data?")) return;

    try {
        const response = await fetch(`${apiUrl}/reset`, { method: 'DELETE' });
        if (response.ok) {
            statusMsg.textContent = "Database cleared.";
            graphData = { nodes: [], links: [] };
            Graph.graphData(graphData);
        } else {
            statusMsg.textContent = "Error clearing data.";
        }
    } catch (e) {
        console.error(e);
        statusMsg.textContent = "Connection error.";
    }
});

toggleLinks.addEventListener('change', (e) => {
    if (Graph) {
        const isVisible = e.target.checked;
        Graph.linkVisibility(isVisible);
    }
});

// Side Panel Elements
const sidePanel = document.getElementById('side-panel');
const closePanelBtn = document.getElementById('close-panel');
const panelTitle = document.getElementById('panel-title');
const panelUrl = document.getElementById('panel-url');
const panelLinks = document.getElementById('panel-links');

closePanelBtn.addEventListener('click', () => {
    sidePanel.classList.remove('open');
});

function focusOnNode(node) {
    if (!node) return;

    // Focus camera
    const distance = 40;
    const distRatio = 1 + distance / Math.hypot(node.x, node.y, node.z);

    Graph.cameraPosition(
        { x: node.x * distRatio, y: node.y * distRatio, z: node.z * distRatio }, // new position
        node, // lookAt ({ x, y, z })
        3000  // ms transition duration
    );

    // Update panel
    showSidePanel(node);

    // Auto-fill input
    startUrlInput.value = node.id;
}

function showSidePanel(node) {
    sidePanel.classList.add('open');
    panelTitle.textContent = node.title || "No Title";

    const linkEl = panelUrl.querySelector('a');
    linkEl.href = node.id;
    linkEl.textContent = node.id;

    // Find connected nodes
    // ForceGraph links can be objects or IDs depending on state. 
    // After initialization, they are objects with source/target properties pointing to node objects.
    const connections = new Set();

    // We need to iterate over all links in graphData
    // Note: graphData.links might contain simplified data or full objects.
    // 3d-force-graph mutates the input data to add x,y,z, etc.
    // Let's assume standard object structure: link.source and link.target are Node objects

    let links = Graph.graphData().links;

    links.forEach(link => {
        let sourceId = typeof link.source === 'object' ? link.source.id : link.source;
        let targetId = typeof link.target === 'object' ? link.target.id : link.target;

        if (sourceId === node.id) {
            // Outgoing
            // We need the actual node object to make it clickable
            // If link.target is an object, use it. If it's an ID, we need to find the node.
            // Usually it's an object after render.
            connections.add(typeof link.target === 'object' ? link.target : graphData.nodes.find(n => n.id === targetId));
        } else if (targetId === node.id) {
            // Incoming
            connections.add(typeof link.source === 'object' ? link.source : graphData.nodes.find(n => n.id === sourceId));
        }
    });

    // Clear list
    panelLinks.innerHTML = '';

    if (connections.size === 0) {
        const li = document.createElement('li');
        li.textContent = "No connections found.";
        panelLinks.appendChild(li);
    } else {
        connections.forEach(connectedNode => {
            if (!connectedNode) return; // Safety check
            const li = document.createElement('li');
            li.textContent = connectedNode.title || connectedNode.id;
            li.title = connectedNode.id; // Tooltip
            li.addEventListener('click', () => {
                focusOnNode(connectedNode);
            });
            panelLinks.appendChild(li);
        });
    }
}

// Init
initGraph();
fetchGraphData(); // Load any existing data
