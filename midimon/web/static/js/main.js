document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const loading = document.getElementById('loading');
    const result = document.getElementById('result');

    // Drag & Drop handlers
    dropZone.addEventListener('click', () => fileInput.click());
    
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#e94560';
    });

    dropZone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#4a5568';
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#4a5568';
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    });

    function handleFile(file) {
        if (!file.name.endsWith('.mid') && !file.name.endsWith('.midi')) {
            alert('Please upload a MIDI file!');
            return;
        }

        // Show loading
        dropZone.classList.add('hidden');
        result.classList.add('hidden');
        loading.classList.remove('hidden');

        const formData = new FormData();
        formData.append('file', file);

        fetch('/analyze', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
                resetUI();
            } else {
                showResult(data, file.name);
            }
        })
        .catch(err => {
            console.error(err);
            alert('An error occurred.');
            resetUI();
        });
    }

    function showResult(creature, filename) {
        loading.classList.add('hidden');
        result.classList.remove('hidden');

        // Update Text
        document.getElementById('creatureType').innerText = creature.type.toUpperCase() + " TYPE";
        document.getElementById('creatureType').style.color = creature.visuals.color;
        document.getElementById('creatureFile').innerText = filename;
        
        const v = creature.visuals;
        document.getElementById('visualDesc').innerText = 
            `A ${v.size}x size ${v.shape} creature with ${v.limbs} limbs and ${v.eyes} eyes. It has a ${v.aura} aura.`;

        // Update Stats
        updateStat('HP', creature.stats.HP);
        updateStat('Attack', creature.stats.Attack);
        updateStat('Defense', creature.stats.Defense);
        updateStat('Speed', creature.stats.Speed);
        updateStat('SpAtk', creature.stats['Sp. Atk']);
        updateStat('SpDef', creature.stats['Sp. Def']);

        // Draw Sprite (Simple CSS representation for now)
        const sprite = document.getElementById('creatureSprite');
        sprite.style.backgroundColor = v.color;
        
        // Shape logic
        if (v.shape === 'Spiky') sprite.style.borderRadius = '0%';
        else if (v.shape === 'Geometric') sprite.style.borderRadius = '10%';
        else if (v.shape === 'Streamlined') sprite.style.borderRadius = '40% 10%';
        else if (v.shape === 'Amorphous') sprite.style.borderRadius = '50% 30% 70% 40%';
        else sprite.style.borderRadius = '50%'; // Blob/Default

        // Size logic
        const scale = Math.min(Math.max(v.size, 0.5), 1.5); // Clamp visual scale
        sprite.style.transform = `scale(${scale})`;
        
        // Aura logic
        if (v.aura === 'Chaotic Glitch') sprite.style.boxShadow = `0 0 20px ${v.color}, 5px 5px 0px #fff`;
        else if (v.aura === 'Pulsing') sprite.style.boxShadow = `0 0 30px ${v.color}`;
        else sprite.style.boxShadow = `0 0 10px ${v.color}`;
    }

    function updateStat(id, value) {
        const bar = document.getElementById('bar' + id);
        const val = document.getElementById('val' + id);
        
        // Normalize 0-255 to 0-100%
        const percentage = Math.min((value / 255) * 100, 100);
        
        bar.style.width = percentage + '%';
        val.innerText = value;
    }

    function resetUI() {
        loading.classList.add('hidden');
        dropZone.classList.remove('hidden');
    }
});
