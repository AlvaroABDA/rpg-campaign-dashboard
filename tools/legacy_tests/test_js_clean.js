
                function updateObjectFields() {
                    const catSelect = document.getElementById('obj-category-select');
                    if(!catSelect) return;
                    const cat = catSelect.value;
                    const isVehicle = cat === 'VEHICULOS / NAVES';
                    const isCreature = false;
                    const hasSpecial = isVehicle;
                    const isStandard = true;
                    
                    document.getElementById('obj-standard-fields').style.display = isStandard ? 'grid' : 'none';
                    document.getElementById('obj-special-fields').style.display = hasSpecial ? 'block' : 'none';
                    
                    document.querySelectorAll('.obj-vehicle-only').forEach(el => el.style.display = isVehicle ? 'block' : 'none');
                    document.querySelectorAll('.obj-creature-only').forEach(el => el.style.display = isCreature ? 'block' : 'none');
                    document.querySelectorAll('.obj-shared').forEach(el => el.style.display = hasSpecial ? 'block' : 'none');
                }
                document.addEventListener("DOMContentLoaded", function() {
                    updateObjectFields();
                });
                