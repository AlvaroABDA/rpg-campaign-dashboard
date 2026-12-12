


                function updateObjectFields() {
                    var catSelect = document.getElementById('obj-category-select');
                    if(!catSelect) return;
                    var cat = catSelect.value;
                    var isVehicle = cat === 'VEHICULOS / NAVES';
                    var isCreature = cat === 'CRIATURAS Y XENOMORFOS';
                    var hasSpecial = isVehicle || isCreature;
                    var isStandard = true;
                    
                    document.getElementById('obj-standard-fields').style.display = isStandard ? 'grid' : 'none';
                    document.getElementById('obj-special-fields').style.display = hasSpecial ? 'block' : 'none';
                    
                    document.querySelectorAll('.obj-vehicle-only').forEach(el => el.style.display = isVehicle ? 'block' : 'none');
                    document.querySelectorAll('.obj-creature-only').forEach(el => el.style.display = isCreature ? 'block' : 'none');
                    document.querySelectorAll('.obj-shared').forEach(el => el.style.display = hasSpecial ? 'block' : 'none');
                }
                setTimeout(function() {
                    updateObjectFields();
                });
                

    function renderInventoryList() {
        var select = document.getElementById('hidden-inventory');
        var list = document.getElementById('inventory-list');
        if (!select || !list) return;
        
        list.innerHTML = '';
        Array.from(select.options).forEach(opt => {
            if (opt.selected) {
                var itemDiv = document.createElement('div');
                itemDiv.className = 'flex';
                itemDiv.style.justifyContent = 'space-between';
                itemDiv.style.alignItems = 'center';
                itemDiv.style.padding = '5px';
                itemDiv.style.background = 'rgba(69, 162, 158, 0.1)';
                itemDiv.style.border = '1px solid rgba(69, 162, 158, 0.3)';
                
                var textSpan = document.createElement('span');
                textSpan.innerText = opt.value;
                textSpan.className = 'font-mono';
                textSpan.style.fontSize = '0.85rem';
                
                var delBtn = document.createElement('button');
                delBtn.type = 'button';
                delBtn.innerText = 'X';
                delBtn.style.background = 'none';
                delBtn.style.border = 'none';
                delBtn.style.color = 'var(--accent-red)';
                delBtn.style.cursor = 'pointer';
                delBtn.onclick = () => {
                    opt.selected = false;
                    renderInventoryList();
                };
                
                itemDiv.appendChild(textSpan);
                itemDiv.appendChild(delBtn);
                list.appendChild(itemDiv);
            }
        });
    }

    function openInventoryModal() {
        document.getElementById('inventory-modal').style.display = 'flex';
        var select = document.getElementById('hidden-inventory');
        Array.from(select.options).forEach(opt => {
            var check = document.getElementById('check-' + opt.getAttribute('data-id'));
            if (check) check.style.display = opt.selected ? 'block' : 'none';
        });
        
        // Setup search logic on open if not already setup
        var invSearch = document.getElementById('inventory-search');
        if (invSearch && !invSearch.hasAttribute('data-bound')) {
            invSearch.setAttribute('data-bound', 'true');
            invSearch.addEventListener('input', function(e) {
                var term = e.target.value.toLowerCase();
                document.querySelectorAll('.inventory-option').forEach(el => {
                    if (el.textContent.toLowerCase().includes(term)) {
                        el.style.display = 'flex';
                    } else {
                        el.style.display = 'none';
                    }
                });
            });
        }
    }

    function closeInventoryModal() {
        document.getElementById('inventory-modal').style.display = 'none';
        renderInventoryList();
    }

    function toggleInventoryItem(objId, objName) {
        var select = document.getElementById('hidden-inventory');
        var opt = Array.from(select.options).find(o => o.value === objName);
        if (opt) {
            opt.selected = !opt.selected;
            var check = document.getElementById('check-' + objId);
            if (check) check.style.display = opt.selected ? 'block' : 'none';
        }
    }
    
    renderInventoryList();

    function switchTab(tabId) {
        document.getElementById('tab-characters').style.display = 'none';
        document.getElementById('tab-locations').style.display = 'none';
        document.getElementById('tab-objects').style.display = 'none';
        document.getElementById('tab-lore').style.display = 'none';
        if(document.getElementById('tab-timeline')) document.getElementById('tab-timeline').style.display = 'none';
        document.getElementById('btn-characters').classList.remove('active');
        document.getElementById('btn-locations').classList.remove('active');
        document.getElementById('btn-objects').classList.remove('active');
        document.getElementById('btn-lore').classList.remove('active');
        if(document.getElementById('btn-timeline')) document.getElementById('btn-timeline').classList.remove('active');
        document.getElementById('tab-' + tabId).style.display = 'block';
        document.getElementById('btn-' + tabId).classList.add('active');
        
        // Refresh SimpleMDE if switching to lore tab
        if(tabId === 'lore' && window.simplemdePublic) {
            setTimeout(() => {
                window.simplemdePublic.codemirror.refresh();
                window.simplemdeSecret.codemirror.refresh();
            }, 10);
        }
    }

    setTimeout(function() {
        renderInventoryList();
        
        window.simplemdePublic = new SimpleMDE({ 
            element: document.getElementById("lore_public"),
            spellChecker: false,
            status: false
        });
        window.simplemdeSecret = new SimpleMDE({ 
            element: document.getElementById("lore_secret"),
            spellChecker: false,
            status: false
        });
    });


    var cropper;
    var pasteZone = document.getElementById('paste-zone');
    var cropperContainer = document.getElementById('cropper-container');
    var imageToCrop = document.getElementById('image-to-crop');

    var currentCropTarget = null;
    var currentB64Full = null;

    pasteZone.addEventListener('paste', function(e) {
        handlePasteWithCrop(e, 'character');
    });

    function handlePasteWithCrop(e, target) {
        var items = (e.clipboardData || e.originalEvent.clipboardData).items;
        for (var index in items) {
            var item = items[index];
            if (item.kind === 'file') {
                var blob = item.getAsFile();
                var reader = new FileReader();
                reader.onload = function(event){
                    var img = new Image();
                    img.onload = function() {
                        var canvas = document.createElement('canvas');
                        var ctx = canvas.getContext('2d');
                        var maxWidth = 1920; // Allow a bit more detail for the full portrait
                        var width = img.width;
                        var height = img.height;
                        
                        if (width > maxWidth) {
                            height = Math.round(height * maxWidth / width);
                            width = maxWidth;
                        }
                        
                        canvas.width = width;
                        canvas.height = height;
                        ctx.drawImage(img, 0, 0, width, height);
                        var b64 = canvas.toDataURL('image/jpeg', 0.85);
                        
                        currentCropTarget = target;
                        currentB64Full = b64;
                        
                        document.getElementById('cropper-title').innerText = target === 'character' ? 'CROP PORTRAIT' : 'CROP OBJECT';
                        cropperContainer.style.display = 'flex';
                        imageToCrop.src = b64;
                        
                        if (cropper) {
                            cropper.destroy();
                        }
                        var aspectRatio = target === 'character' ? 280 / 250 : NaN;
                        cropper = new Cropper(imageToCrop, {
                            aspectRatio: aspectRatio,
                            viewMode: 1,
                            background: false
                        });
                    };
                    img.src = event.target.result;
                };
                reader.readAsDataURL(blob);
                e.preventDefault();
            }
        }
    }

    document.getElementById('btn-cancel-crop').addEventListener('click', () => {
        cropperContainer.style.display = 'none';
        if (cropper) {
            cropper.destroy();
            cropper = null;
        }
        currentCropTarget = null;
        currentB64Full = null;
    });

    document.getElementById('btn-apply-crop').addEventListener('click', () => {
        if (!cropper) return;
        var canvas = cropper.getCroppedCanvas();
        if (!canvas) return;
        var croppedB64 = canvas.toDataURL('image/jpeg', 0.8);
        
        if (currentCropTarget === 'character') {
            document.getElementById('preview-portrait').src = croppedB64;
            document.getElementById('preview-portrait').style.display = 'block';
            document.getElementById('portrait-input').value = croppedB64;
            document.getElementById('portrait-full-input').value = currentB64Full;
            pasteZone.style.borderColor = 'var(--accent-green-bright)';
        } else if (currentCropTarget === 'object') {
            document.getElementById('preview-obj').src = croppedB64;
            document.getElementById('preview-obj').style.display = 'block';
            document.getElementById('obj_image').value = croppedB64;
            document.getElementById('obj_image_full').value = currentB64Full;
            document.getElementById('paste-zone-obj').style.borderColor = 'var(--accent-green-bright)';
        }
        
        cropperContainer.style.display = 'none';
        cropper.destroy();
        cropper = null;
        currentCropTarget = null;
        currentB64Full = null;
    });

    var editorSearch = document.getElementById('editorSearch');
    if (editorSearch) {
        editorSearch.addEventListener('input', function(e) {
            var term = e.target.value.toUpperCase();
            document.querySelectorAll('.editor-char-item').forEach(el => {
                var dataName = el.getAttribute('data-name') || '';
                if (dataName.includes(term)) {
                    el.style.display = 'block';
                } else {
                    el.style.display = 'none';
                }
            });
        });
    }

    var editorLocSearch = document.getElementById('editorLocSearch');
    if (editorLocSearch) {
        editorLocSearch.addEventListener('input', function(e) {
            var term = e.target.value.toUpperCase();
            document.querySelectorAll('.editor-loc-item').forEach(el => {
                var dataName = el.getAttribute('data-name') || '';
                if (dataName.includes(term)) {
                    el.style.display = 'block';
                } else {
                    el.style.display = 'none';
                }
            });
        });
    }
    
    // Location Images Logic
    var envImages = [];
    var mapImages = [];
    var galleryImages = [];
    var objGalleryImages = [];
    var mainEnvIdx = 0;
    var mainMapIdx = 0;
    var mainObjIdx = 0;

    function renderThumbnails(type) {
        var container = document.getElementById(type + '-thumbnails');
        if (!container) return; // Might be on Character tab reload
        var images = type === 'env' ? envImages : (type === 'map' ? mapImages : (type === 'obj-gallery' ? objGalleryImages : galleryImages));
        var mainIdx = type === 'env' ? mainEnvIdx : (type === 'map' ? mainMapIdx : (type === 'obj-gallery' ? mainObjIdx : 0));
        
        container.innerHTML = '';
        images.forEach((imgSrc, idx) => {
            var div = document.createElement('div');
            div.style.position = 'relative';
            div.style.border = (idx === mainIdx && type !== 'gallery') ? '2px solid var(--accent-amber)' : '1px solid #333';
            
            var img = document.createElement('img');
            img.src = imgSrc;
            img.style.width = '100%';
            img.style.height = '100px';
            img.style.objectFit = 'cover';
            img.style.display = 'block';
            
            var controls = document.createElement('div');
            controls.style.display = 'flex';
            controls.style.justifyContent = (type === 'gallery' || type === 'obj-gallery') ? 'space-between' : 'space-between';
            controls.style.padding = '5px';
            controls.style.background = '#111';
            
            if (type !== 'gallery') {
                var mainBtn = document.createElement('button');
                mainBtn.type = 'button';
                mainBtn.innerText = idx === mainIdx ? '★ MAIN' : '☆';
                mainBtn.style.background = 'none';
                mainBtn.style.border = 'none';
                mainBtn.style.color = idx === mainIdx ? 'var(--accent-amber)' : '#888';
                mainBtn.style.cursor = 'pointer';
                mainBtn.onclick = () => {
                    if(type === 'env') { mainEnvIdx = idx; document.getElementById('main_env_idx').value = idx; }
                    else if(type === 'map') { mainMapIdx = idx; document.getElementById('main_map_idx').value = idx; }
                    else if(type === 'obj-gallery') { mainObjIdx = idx; document.getElementById('obj_main_image_idx').value = idx; }
                    renderThumbnails(type);
                };
                controls.appendChild(mainBtn);
            }
            
            var delBtn = document.createElement('button');
            delBtn.type = 'button';
            delBtn.innerText = 'X';
            delBtn.style.background = 'none';
            delBtn.style.border = 'none';
            delBtn.style.color = 'var(--accent-red)';
            delBtn.style.cursor = 'pointer';
            delBtn.onclick = () => {
                images.splice(idx, 1);
                if (type !== 'gallery') {
                    if (mainIdx === idx) {
                        if (type === 'env') mainEnvIdx = 0; else if (type === 'map') mainMapIdx = 0; else if (type === 'obj-gallery') mainObjIdx = 0;
                    } else if (mainIdx > idx) {
                        if (type === 'env') mainEnvIdx--; else if (type === 'map') mainMapIdx--; else if (type === 'obj-gallery') mainObjIdx--;
                    }
                }
                if(type === 'env') document.getElementById('env_images_json').value = JSON.stringify(images);
                else if(type === 'map') document.getElementById('map_images_json').value = JSON.stringify(images);
                else if(type === 'obj-gallery') document.getElementById('obj_gallery_images_json').value = JSON.stringify(images);
                else document.getElementById('gallery_images_json').value = JSON.stringify(images);
                renderThumbnails(type);
            };
            
            controls.appendChild(delBtn);
            div.appendChild(img);
            div.appendChild(controls);
            container.appendChild(div);
        });
        
        if(type === 'env') document.getElementById('env_images_json').value = JSON.stringify(images);
        else if(type === 'map') document.getElementById('map_images_json').value = JSON.stringify(images);
        else if(type === 'obj-gallery') document.getElementById('obj_gallery_images_json').value = JSON.stringify(images);
        else document.getElementById('gallery_images_json').value = JSON.stringify(images);
    }
    
    // Initial render
    renderThumbnails('env');
    renderThumbnails('map');
    renderThumbnails('gallery');
    renderThumbnails('obj-gallery');

    function handlePaste(e, type) {
        var items = (e.clipboardData || e.originalEvent.clipboardData).items;
        for (var index in items) {
            var item = items[index];
            if (item.kind === 'file') {
                var blob = item.getAsFile();
                var reader = new FileReader();
                reader.onload = function(event){
                    var img = new Image();
                    img.onload = function() {
                        // Resize to max 1024px width to save space
                        var canvas = document.createElement('canvas');
                        var ctx = canvas.getContext('2d');
                        var maxWidth = 1024;
                        var width = img.width;
                        var height = img.height;
                        
                        if (width > maxWidth) {
                            height = Math.round(height * maxWidth / width);
                            width = maxWidth;
                        }
                        
                        canvas.width = width;
                        canvas.height = height;
                        ctx.drawImage(img, 0, 0, width, height);
                        var b64 = canvas.toDataURL('image/jpeg', 0.8);
                        
                        if(type === 'env') envImages.push(b64);
                        else if(type === 'map') mapImages.push(b64);
                        else if(type === 'obj-gallery') objGalleryImages.push(b64);
                        else galleryImages.push(b64);
                        
                        renderThumbnails(type);
                    };
                    img.src = event.target.result;
                };
                reader.readAsDataURL(blob);
                e.preventDefault();
            }
        }
    }

    var pasteZoneEnv = document.getElementById('paste-zone-env');
    var pasteZoneMap = document.getElementById('paste-zone-map');
    var pasteZoneGallery = document.getElementById('paste-zone-gallery');
    var pasteZoneObjGallery = document.getElementById('paste-zone-obj-gallery');
    
    // Helper to ensure paste zones get focus on click
    [pasteZone, document.getElementById('paste-zone-obj'), pasteZoneEnv, pasteZoneMap, pasteZoneGallery, pasteZoneObjGallery].forEach(zone => {
        if (zone) {
            zone.addEventListener('click', function() {
                this.focus();
            });
            // Add visual focus indication
            zone.addEventListener('focus', function() {
                this.style.backgroundColor = 'rgba(69, 162, 158, 0.2)';
            });
            zone.addEventListener('blur', function() {
                this.style.backgroundColor = 'transparent';
            });
        }
    });

    if (pasteZoneEnv) pasteZoneEnv.addEventListener('paste', (e) => handlePaste(e, 'env'));
    if (pasteZoneMap) pasteZoneMap.addEventListener('paste', (e) => handlePaste(e, 'map'));
    if (pasteZoneGallery) pasteZoneGallery.addEventListener('paste', (e) => handlePaste(e, 'gallery'));
    if (pasteZoneObjGallery) pasteZoneObjGallery.addEventListener('paste', (e) => handlePaste(e, 'obj-gallery'));

    var pasteZoneObj = document.getElementById('paste-zone-obj');
    if (pasteZoneObj) {
        pasteZoneObj.addEventListener('paste', function(e) {
            handlePasteWithCrop(e, 'object');
        });
    }

    // Global paste handler to catch pastes when users forget to click a zone
    document.addEventListener('paste', function(e) {
        // Ignore if they are typing in an input or textarea
        if (document.activeElement && (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA')) {
            return;
        }
        
        // Ignore if a paste zone is already focused (it will handle itself)
        if (document.activeElement && document.activeElement.id && document.activeElement.id.startsWith('paste-zone')) {
            return;
        }

        // Determine active tab
        var activeTab = document.querySelector('.tab-btn.active');
        if (!activeTab) return;
        var tabId = activeTab.id;

        if (tabId === 'btn-characters') {
            // Check if gallery is visible in viewport, if they are scrolled down to it
            var rect = document.getElementById('paste-zone-gallery').getBoundingClientRect();
            if (rect.top >= 0 && rect.bottom <= window.innerHeight) {
                handlePaste(e, 'gallery');
                alert("Auto-routed paste to Character Gallery!");
            } else {
                handlePasteWithCrop(e, 'character');
            }
        } else if (tabId === 'btn-locations') {
            var rectMap = document.getElementById('paste-zone-map').getBoundingClientRect();
            if (rectMap.top >= 0 && rectMap.bottom <= window.innerHeight) {
                handlePaste(e, 'map');
                alert("Auto-routed paste to Map Gallery!");
            } else {
                handlePaste(e, 'env');
                alert("Auto-routed paste to Environment Gallery!");
            }
        } else if (tabId === 'btn-objects') {
            var rectObjGal = document.getElementById('paste-zone-obj-gallery').getBoundingClientRect();
            if (rectObjGal.top >= 0 && rectObjGal.bottom <= window.innerHeight) {
                handlePaste(e, 'obj-gallery');
                alert("Auto-routed paste to Object/Creature Gallery!");
            } else {
                handlePasteWithCrop(e, 'object');
            }
        }
    });

    var actionTable = [];
    
    function renderActionTable() {
        var container = document.getElementById('action-table-rows');
        if (!container) return;
        container.innerHTML = '';
        
        actionTable.forEach((action, idx) => {
            var row = document.createElement('div');
            row.style.display = 'flex';
            row.style.gap = '10px';
            
            var rollInput = document.createElement('input');
            rollInput.type = 'number';
            rollInput.value = action.result;
            rollInput.style.width = '60px';
            rollInput.onchange = (e) => { actionTable[idx].result = e.target.value; updateActionTableJson(); };
            
            var actionInput = document.createElement('input');
            actionInput.type = 'text';
            actionInput.value = action.action;
            actionInput.style.flex = '1';
            actionInput.onchange = (e) => { actionTable[idx].action = e.target.value; updateActionTableJson(); };
            
            var delBtn = document.createElement('button');
            delBtn.type = 'button';
            delBtn.innerText = 'X';
            delBtn.className = 'action-btn';
            delBtn.style.padding = '5px 10px';
            delBtn.style.background = 'var(--accent-red)';
            delBtn.onclick = () => {
                actionTable.splice(idx, 1);
                renderActionTable();
                updateActionTableJson();
            };
            
            row.appendChild(rollInput);
            row.appendChild(actionInput);
            row.appendChild(delBtn);
            container.appendChild(row);
        });
        updateActionTableJson();
    }
    
    function addActionRow() {
        actionTable.push({ result: actionTable.length + 1, action: '' });
        renderActionTable();
    }
    
    function updateActionTableJson() {
        var hidden = document.getElementById('action_table_json');
        if (hidden) hidden.value = JSON.stringify(actionTable);
    }
    
    renderActionTable();
    
    // Object Filtering Logic
    var currentEditorObjCat = 'ALL';
    function filterEditorObjs(cat, btnElement) {
        currentEditorObjCat = cat;
        if (btnElement) {
            var btns = document.getElementById('editorObjTabs').querySelectorAll('button');
            btns.forEach(b => b.classList.remove('active'));
            btnElement.classList.add('active');
        }
        applyEditorObjFilters();
    }
    
    function applyEditorObjFilters() {
        var term = document.getElementById('editorObjSearch').value.toLowerCase();
        document.querySelectorAll('.editor-obj-item').forEach(item => {
            var name = item.textContent.toLowerCase();
            var cat = item.getAttribute('data-category');
            var show = true;
            if (currentEditorObjCat !== 'ALL' && cat !== currentEditorObjCat) show = false;
            if (term && !name.includes(term)) show = false;
            item.style.display = show ? 'block' : 'none';
        });
    }
    
    var editorObjSearchInput = document.getElementById('editorObjSearch');
    if (editorObjSearchInput) {
        editorObjSearchInput.addEventListener('input', applyEditorObjFilters);
    }

    function updateCharacterFields() {
        var typeSelect = document.getElementById('char-type-select');
        if (!typeSelect) return;
        
        var val = typeSelect.value.toLowerCase();
        var isCreature = (val === 'creature');
        
        console.log("updateCharacterFields logic running -> val:", val, "isCreature:", isCreature);
        
        var humanFields = document.getElementById('char-human-fields');
        var creatureFields = document.getElementById('char-creature-fields');
        
        if (humanFields) {
            if (isCreature) {
                humanFields.setAttribute('style', 'display: none !important');
            } else {
                humanFields.setAttribute('style', 'display: block !important');
            }
        }
        if (creatureFields) {
            if (isCreature) {
                creatureFields.setAttribute('style', 'display: block !important; margin-bottom: 20px;');
            } else {
                creatureFields.setAttribute('style', 'display: none !important; margin-bottom: 20px;');
            }
        }
    }
    
    // Run multiple times to absolutely ensure UI state is synced after DOM changes/framework quirks
    setTimeout(updateCharacterFields, 50);
    setTimeout(updateCharacterFields, 200);
    setTimeout(updateCharacterFields, 500);
    
    // Fallback bindings if DOM needs it
    document.addEventListener("DOMContentLoaded", function() {
        updateCharacterFields();
    });


        function toggleGMMode() {
            fetch('/api/toggle_gm', { method: 'POST' })
                .then(r => r.json())
                .then(data => { window.location.reload(); });
        }
    
