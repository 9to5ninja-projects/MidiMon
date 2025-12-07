document.addEventListener('DOMContentLoaded', () => {
    console.log("MidiMon JS Loaded"); // Debug log
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const loading = document.getElementById('loading');
    const result = document.getElementById('result');

    // Navigation
    const btnAnalyzer = document.getElementById('btnAnalyzer');
    const btnParty = document.getElementById('btnParty');
    const btnLibrary = document.getElementById('btnLibrary');
    const btnBreeding = document.getElementById('btnBreeding');
    const btnBattle = document.getElementById('btnBattle');
    
    const analyzerView = document.getElementById('analyzerView');
    const partyView = document.getElementById('partyView');
    const libraryView = document.getElementById('libraryView');
    const breedingView = document.getElementById('breedingView');
    const battleView = document.getElementById('battleView');

    function switchTab(tabName) {
        // Reset all
        [btnAnalyzer, btnParty, btnLibrary, btnBreeding, btnBattle].forEach(b => b && b.classList.remove('active'));
        [analyzerView, partyView, libraryView, breedingView, battleView].forEach(v => v && v.classList.add('hidden'));

        // Activate selected
        if (tabName === 'analyzer') {
            btnAnalyzer.classList.add('active');
            analyzerView.classList.remove('hidden');
        } else if (tabName === 'party') {
            btnParty.classList.add('active');
            partyView.classList.remove('hidden');
            loadParty();
        } else if (tabName === 'library') {
            btnLibrary.classList.add('active');
            libraryView.classList.remove('hidden');
            loadLibrary();
        } else if (tabName === 'breeding') {
            btnBreeding.classList.add('active');
            breedingView.classList.remove('hidden');
            loadBreedingParty();
        } else if (tabName === 'battle') {
            btnBattle.classList.add('active');
            battleView.classList.remove('hidden');
        }
    }

    if (btnAnalyzer) btnAnalyzer.addEventListener('click', () => switchTab('analyzer'));
    if (btnParty) btnParty.addEventListener('click', () => switchTab('party'));
    if (btnLibrary) btnLibrary.addEventListener('click', () => switchTab('library'));
    if (btnBreeding) btnBreeding.addEventListener('click', () => switchTab('breeding'));
    if (btnBattle) btnBattle.addEventListener('click', () => switchTab('battle'));

    // Drag & Drop handlers
    if (dropZone && fileInput) {
        dropZone.addEventListener('click', () => {
            console.log("DropZone clicked"); // Debug log
            fileInput.click();
        });
    } else {
        console.error("DropZone or FileInput not found!");
    }
    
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
        const allowedExtensions = ['.mid', '.midi', '.mp3', '.wav', '.ogg'];
        const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
        
        if (!allowedExtensions.includes(ext)) {
            alert('Please upload a MIDI or Audio file (MP3/WAV/OGG)!');
            return;
        }

        // Show loading
        dropZone.classList.add('hidden');
        result.classList.add('hidden');
        loading.classList.remove('hidden');
        
        // Update loading text for audio
        const loadingText = document.querySelector('#loading p');
        if (ext !== '.mid' && ext !== '.midi') {
            loadingText.innerText = "Converting Audio to Genome...";
        } else {
            loadingText.innerText = "Analyzing Genome...";
        }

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
        currentCreature = creature; // Store for saving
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
        else if (v.shape === 'Glitchy') {
            sprite.style.borderRadius = '5%';
            sprite.style.clipPath = 'polygon(20% 0%, 80% 0%, 100% 20%, 100% 80%, 80% 100%, 20% 100%, 0% 80%, 0% 20%)';
            sprite.style.border = '2px dashed #fff';
        }
        else sprite.style.borderRadius = '50%'; // Blob/Default

        // Size logic
        const scale = Math.min(Math.max(v.size, 0.5), 1.5); // Clamp visual scale
        
        // Animation Logic
        sprite.style.setProperty('--base-scale', scale);
        sprite.classList.add('animated');
        
        // Tempo logic (BPM -> Animation Duration)
        const bpm = creature.genome.tempo || 120;
        // If BPM is crazy high/low, clamp it for visual sanity
        const safeBpm = Math.min(Math.max(bpm, 40), 300);
        const duration = 60 / safeBpm;
        sprite.style.animationDuration = `${duration}s`;
        
        // Aura logic
        if (v.aura === 'Chaotic Glitch' || v.shape === 'Glitchy') {
            sprite.style.boxShadow = `0 0 20px ${v.color}, 5px 5px 0px #fff`;
            sprite.style.animationName = 'glitch-pulse';
        }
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

    // Library Logic
    let libraryData = [];

    function loadLibrary() {
        fetch('/library')
            .then(res => res.json())
            .then(data => {
                libraryData = data;
                renderLibrary(data);
            })
            .catch(err => console.error("Failed to load library", err));
    }

    function renderLibrary(creatures) {
        const grid = document.getElementById('libraryGrid');
        if (!grid) return;
        grid.innerHTML = '';
        
        creatures.forEach(c => {
            const card = document.createElement('div');
            card.className = 'library-card';
            card.style.borderTop = `4px solid ${c.visuals.color}`;
            
            // Simple mini-sprite logic
            let borderRadius = '50%';
            if (c.visuals.shape === 'Spiky') borderRadius = '0%';
            else if (c.visuals.shape === 'Geometric') borderRadius = '10%';
            
            card.innerHTML = `
                <div class="mini-sprite" style="background-color: ${c.visuals.color}; border-radius: ${borderRadius}"></div>
                <div class="info">
                    <div class="type-badge" style="background-color: ${c.visuals.color}22; color: ${c.visuals.color}">${c.type}</div>
                    <div class="key-sig">${c.genome.key_signature}</div>
                    <div class="fname" title="${c.genome.filename}">${c.genome.filename.substring(0, 15)}...</div>
                </div>
            `;
            card.onclick = () => showLibraryDetail(c);
            grid.appendChild(card);
        });
    }
    
    // Filter Logic
    const filterType = document.getElementById('filterType');
    if (filterType) {
        filterType.addEventListener('change', (e) => {
            const type = e.target.value;
            if (type === 'all') renderLibrary(libraryData);
            else renderLibrary(libraryData.filter(c => c.type === type));
        });
    }
    
    const searchLib = document.getElementById('searchLibrary');
    if (searchLib) {
        searchLib.addEventListener('input', (e) => {
            const term = e.target.value.toLowerCase();
            renderLibrary(libraryData.filter(c => 
                c.genome.filename.toLowerCase().includes(term) || 
                c.type.toLowerCase().includes(term)
            ));
        });
    }
    
    // Breeding Logic
    let selectingForSlot = 0;
    let selectedParent1 = null;
    let selectedParent2 = null;
    let offspringCreature = null;

    function loadBreedingParty() {
        fetch('/party')
            .then(res => res.json())
            .then(data => {
                renderBreedingParty(data);
            })
            .catch(err => console.error("Failed to load party", err));
    }

    function renderBreedingParty(creatures) {
        const grid = document.getElementById('breedingPartyGrid');
        if (!grid) return;
        grid.innerHTML = '';
        
        creatures.forEach((c, index) => {
            const card = document.createElement('div');
            card.className = 'library-card';
            card.style.borderTop = `4px solid ${c.visuals.color}`;
            card.style.cursor = 'pointer';
            
            // Simple mini-sprite logic
            let borderRadius = '50%';
            if (c.visuals.shape === 'Spiky') borderRadius = '0%';
            else if (c.visuals.shape === 'Geometric') borderRadius = '10%';
            else if (c.visuals.shape === 'Glitchy') borderRadius = '5%';
            
            card.innerHTML = `
                <div class="mini-sprite" style="background-color: ${c.visuals.color}; border-radius: ${borderRadius}; box-shadow: 0 0 10px ${c.visuals.color}"></div>
                <h3>${c.genome.filename}</h3>
                <p class="type-badge">${c.type}</p>
            `;
            
            card.onclick = () => selectParent(index, c);
            grid.appendChild(card);
        });
    }

    function selectParent(index, creature) {
        if (selectedParent1 === null) {
            selectedParent1 = { index, creature };
            updateSlot(1, creature);
        } else if (selectedParent2 === null) {
            if (selectedParent1.index === index) return; // Prevent self-breeding
            selectedParent2 = { index, creature };
            updateSlot(2, creature);
        }
        
        checkBreedButton();
    }

    function updateSlot(slotNum, creature) {
        const slot = document.getElementById(`slotParent${slotNum}`);
        slot.innerHTML = `
            <div class="mini-sprite" style="background-color: ${creature.visuals.color}; width: 50px; height: 50px; margin: 0 auto;"></div>
            <p>${creature.genome.filename}</p>
        `;
        slot.classList.add('filled');
    }

    window.clearSlot = function(slotNum) {
        if (slotNum === 1) {
            selectedParent1 = null;
            document.getElementById('slotParent1').innerHTML = '<div class="slot-placeholder">Select Parent 1</div>';
            document.getElementById('slotParent1').classList.remove('filled');
        } else {
            selectedParent2 = null;
            document.getElementById('slotParent2').innerHTML = '<div class="slot-placeholder">Select Parent 2</div>';
            document.getElementById('slotParent2').classList.remove('filled');
        }
        checkBreedButton();
    };

    function checkBreedButton() {
        const btn = document.getElementById('btnBreed');
        btn.disabled = !(selectedParent1 && selectedParent2);
    }

    const btnBreed = document.getElementById('btnBreed');
    if (btnBreed) {
        btnBreed.addEventListener('click', () => {
            if (!selectedParent1 || !selectedParent2) return;
            
            btnBreed.innerText = "Breeding...";
            btnBreed.disabled = true;
            
            fetch('/breed', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    parent1_index: selectedParent1.index,
                    parent2_index: selectedParent2.index
                })
            })
            .then(res => res.json())
            .then(data => {
                btnBreed.innerText = "BREED";
                btnBreed.disabled = false;
                
                if (data.error) {
                    alert(data.error);
                } else {
                    showOffspring(data);
                }
            })
            .catch(err => {
                console.error(err);
                btnBreed.innerText = "BREED";
                btnBreed.disabled = false;
                alert("Breeding failed.");
            });
        });
    }

    function showOffspring(creature) {
        offspringCreature = creature;
        const resultDiv = document.getElementById('breedingResult');
        const cardDiv = document.getElementById('offspringCard');
        
        resultDiv.classList.remove('hidden');
        
        // Reuse the main result card HTML structure but injected here
        // Simplified for now
        const v = creature.visuals;
        cardDiv.innerHTML = `
            <div class="card-header">
                <h2 style="color: ${v.color}">${creature.type.toUpperCase()} TYPE</h2>
                <span class="filename">${creature.genome.filename}</span>
            </div>
            <div class="visual-container">
                <div id="offspringSprite" style="
                    width: 100px; height: 100px; 
                    background-color: ${v.color}; 
                    border-radius: ${v.shape === 'Spiky' ? '0%' : '50%'};
                    box-shadow: 0 0 20px ${v.color};
                    animation: pulse 1s infinite;
                "></div>
            </div>
            <div class="stats-container">
                <p>HP: ${creature.stats.HP} | ATK: ${creature.stats.Attack} | SPD: ${creature.stats.Speed}</p>
            </div>
        `;
    }

    const btnSaveOffspring = document.getElementById('btnSaveOffspring');
    if (btnSaveOffspring) {
        btnSaveOffspring.addEventListener('click', () => {
            if (!offspringCreature) return;
            
            fetch('/party/add', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(offspringCreature)
            })
            .then(res => res.json())
            .then(data => {
                if (data.error) alert(data.error);
                else {
                    alert('Offspring saved to Party!');
                    loadBreedingParty(); // Refresh list
                }
            });
        });
    }

    // Update Library Click Handler
    function showLibraryDetail(creature) {
        if (selectingForSlot > 0) {
            // Breeding selection
            if (selectingForSlot === 1) {
                selectedParent1 = creature;
                updateSlot(1, creature);
            } else {
                selectedParent2 = creature;
                updateSlot(2, creature);
            }
            selectingForSlot = 0;
            switchTab('breeding');
            checkBreedButton();
        } else if (selectingFighter > 0) {
            // Battle selection
            if (selectingFighter === 1) {
                fighter1 = creature;
                updateFighterSlot(fighter1Card, creature);
            } else {
                fighter2 = creature;
                updateFighterSlot(fighter2Card, creature);
            }
            selectingFighter = 0;
            switchTab('battle');
            checkBattleButton();
        } else {
            // Normal view mode
            switchTab('analyzer');
            showResult(creature, creature.genome.filename);
            dropZone.classList.add('hidden');
        }
    }

    let currentCreature = null;
    const btnSaveToParty = document.getElementById('btnSaveToParty');
    
    if (btnSaveToParty) {
        btnSaveToParty.addEventListener('click', () => {
            if (!currentCreature) return;
            
            fetch('/party/add', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentCreature)
            })
            .then(res => res.json())
            .then(data => {
                if (data.error) alert(data.error);
                else alert('Saved to Party!');
            })
            .catch(err => console.error(err));
        });
    }

    function updateFighterSlot(slot, creature) {
        slot.classList.add('filled');
        slot.style.borderColor = creature.visuals.color;
        
        // Reuse the mini-sprite logic or create a bigger one
        let borderRadius = '50%';
        if (creature.visuals.shape === 'Spiky') borderRadius = '0%';
        else if (creature.visuals.shape === 'Geometric') borderRadius = '10%';

        slot.innerHTML = `
            <div class="creature-card" style="border-top: 4px solid ${creature.visuals.color}; padding: 10px;">
                <div class="mini-sprite" style="background-color: ${creature.visuals.color}; border-radius: ${borderRadius}; width: 60px; height: 60px; margin: 0 auto;"></div>
                <div class="info" style="text-align: center; margin-top: 10px;">
                    <div class="type-badge" style="background-color: ${creature.visuals.color}22; color: ${creature.visuals.color}">${creature.type}</div>
                    <div style="font-size: 0.8em; margin-top: 5px;">${creature.genome.filename.substring(0, 20)}...</div>
                    
                    <!-- Battle HP Bar -->
                    <div class="battle-hp-container" style="width: 100%; height: 10px; background: #333; margin-top: 5px; border-radius: 5px; overflow: hidden;">
                        <div class="battle-hp-bar" id="hp-bar-${slot.id}" style="width: 100%; height: 100%; background: #22c55e; transition: width 0.3s;"></div>
                    </div>
                    <div style="font-size: 0.7em; color: #aaa;">HP: ${creature.stats.HP}</div>
                </div>
            </div>
        `;
    }

    function checkBattleButton() {
        if (fighter1 && fighter2) {
            btnStartBattle.disabled = false;
        } else {
            btnStartBattle.disabled = true;
        }
    }

    // Battle Logic
    let fighter1 = null;
    let fighter2 = null;
    let selectingFighter = 0; // 0 = none, 1 = fighter1, 2 = fighter2

    const fighter1Card = document.getElementById('fighter1');
    const fighter2Card = document.getElementById('fighter2');
    const btnStartBattle = document.getElementById('btnStartBattle');
    const battleLog = document.getElementById('battleLog');

    if (fighter1Card) {
        fighter1Card.addEventListener('click', () => {
            selectingFighter = 1;
            fighter1Card.classList.add('selected');
            fighter2Card.classList.remove('selected');
            switchTab('library');
            // Add visual cue that we are selecting
            document.querySelector('.library-grid').style.cursor = 'crosshair';
        });
    }

    if (fighter2Card) {
        fighter2Card.addEventListener('click', () => {
            selectingFighter = 2;
            fighter2Card.classList.add('selected');
            fighter1Card.classList.remove('selected');
            switchTab('library');
            document.querySelector('.library-grid').style.cursor = 'crosshair';
        });
    }

    if (btnStartBattle) {
        btnStartBattle.addEventListener('click', () => {
            if (!fighter1 || !fighter2) return;
            
            battleLog.innerHTML = '<div class="log-entry">Battle starting...</div>';
            battleLog.classList.remove('hidden');
            btnStartBattle.disabled = true;

            fetch('/battle', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    fighter1: fighter1.genome.filename,
                    fighter2: fighter2.genome.filename
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    battleLog.innerHTML += `<div class="log-entry damage">Error: ${data.error}</div>`;
                } else {
                    displayBattleLog(data.log, data.winner);
                }
                btnStartBattle.disabled = false;
            })
            .catch(err => {
                console.error(err);
                battleLog.innerHTML += `<div class="log-entry damage">Network Error</div>`;
                btnStartBattle.disabled = false;
            });
        });
    }

    function displayBattleLog(log, winner) {
        battleLog.innerHTML = '';
        let delay = 0;
        
        // Reset HP bars
        const bar1 = document.getElementById('hp-bar-fighter1');
        const bar2 = document.getElementById('hp-bar-fighter2');
        if(bar1) { bar1.style.width = '100%'; bar1.style.backgroundColor = '#22c55e'; }
        if(bar2) { bar2.style.width = '100%'; bar2.style.backgroundColor = '#22c55e'; }
        
        log.forEach(entry => {
            setTimeout(() => {
                const div = document.createElement('div');
                div.className = `log-entry ${entry.type || ''}`;
                div.textContent = entry.message;
                battleLog.appendChild(div);
                battleLog.scrollTop = battleLog.scrollHeight;
                
                // Update HP Bars
                if (entry.f1_hp !== undefined && bar1) {
                    const pct1 = Math.max(0, (entry.f1_hp / entry.f1_max) * 100);
                    bar1.style.width = `${pct1}%`;
                    // Color change on low health
                    if (pct1 < 20) bar1.style.backgroundColor = '#ef4444';
                    else if (pct1 < 50) bar1.style.backgroundColor = '#fbbf24';
                }
                if (entry.f2_hp !== undefined && bar2) {
                    const pct2 = Math.max(0, (entry.f2_hp / entry.f2_max) * 100);
                    bar2.style.width = `${pct2}%`;
                    if (pct2 < 20) bar2.style.backgroundColor = '#ef4444';
                    else if (pct2 < 50) bar2.style.backgroundColor = '#fbbf24';
                }
                
            }, delay);
            delay += 800; // Slower delay to follow the action
        });

        setTimeout(() => {
            const winDiv = document.createElement('div');
            winDiv.className = 'log-entry win';
            winDiv.textContent = `Winner: ${winner}!`;
            battleLog.appendChild(winDiv);
            battleLog.scrollTop = battleLog.scrollHeight;
        }, delay);
    }

    // Party Logic
    function loadParty() {
        fetch('/party')
            .then(res => res.json())
            .then(data => {
                renderParty(data);
            })
            .catch(err => console.error("Failed to load party", err));
    }

    function renderParty(creatures) {
        const grid = document.getElementById('partyGrid');
        if (!grid) return;
        grid.innerHTML = '';
        
        if (creatures.length === 0) {
            grid.innerHTML = '<p>Your party is empty. Go analyze some music!</p>';
            return;
        }
        
        creatures.forEach((c, index) => {
            const card = document.createElement('div');
            card.className = 'library-card';
            card.style.borderTop = `4px solid ${c.visuals.color}`;
            
            // Simple mini-sprite logic
            let borderRadius = '50%';
            if (c.visuals.shape === 'Spiky') borderRadius = '0%';
            else if (c.visuals.shape === 'Geometric') borderRadius = '10%';
            else if (c.visuals.shape === 'Glitchy') borderRadius = '5%';
            
            card.innerHTML = `
                <div class="mini-sprite" style="background-color: ${c.visuals.color}; border-radius: ${borderRadius}; box-shadow: 0 0 10px ${c.visuals.color}"></div>
                <h3>${c.genome.filename}</h3>
                <p class="type-badge">${c.type}</p>
                <div class="mini-stats">
                    <span>HP: ${c.stats.HP}</span>
                    <span>ATK: ${c.stats.Attack}</span>
                    <span>SPD: ${c.stats.Speed}</span>
                </div>
                <button class="btn-remove" onclick="removeFromParty(${index})">Release</button>
            `;
            grid.appendChild(card);
        });
    }

    // Expose to global scope for onclick
    window.removeFromParty = function(index) {
        if (!confirm('Are you sure you want to release this creature?')) return;
        
        fetch('/party/remove', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ index: index })
        })
        .then(res => res.json())
        .then(data => {
            if (data.error) alert(data.error);
            else loadParty(); // Reload
        })
        .catch(err => console.error(err));
    };

    // Hook into createCard to handle selection
    // We need to modify the existing createCard or the place where it's called
    // Since createCard is likely inside loadLibrary or similar, we need to find it.
});
