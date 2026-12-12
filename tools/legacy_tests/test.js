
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
                