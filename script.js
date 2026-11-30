
document.addEventListener("DOMContentLoaded", function () {

    const registrationForm = document.getElementById("registrationForm");

    // Load parking slot status from MySQL
    async function loadSlotStatus() {
        try {
            const response = await fetch("/slots_status");
            const result = await response.json();

            if (!response.ok) {
                console.error("Slot status error:", result);
                return;
            }

            const occupiedSlots = result.occupied_slots || [];

            document.querySelectorAll("#slotsContainer .slot").forEach(slot => {

                const slotNumber = slot.dataset.slot;
                const slotName = "Slot " + slotNumber;

                if (occupiedSlots.includes(slotName)) {
                    slot.classList.add("occupied");
                } else {
                    slot.classList.remove("occupied");
                }

            });

        } catch (error) {
            console.error("Unable to load parking slots:", error);
        }
    }

    // Make function available to index.html
    window.loadSlotStatus = loadSlotStatus;

    // Load status when website opens
    loadSlotStatus();


    // User Registration
    if (registrationForm) {

        registrationForm.addEventListener("submit", async function (event) {

            event.preventDefault();

            const name = document.getElementById("name").value.trim();
            const phone = document.getElementById("phone").value.trim();
            const rfid = document.getElementById("rfid").value.trim();
            const vehicle = document.getElementById("vehicle").value.trim();
            const slot = document.getElementById("slot").value;

            if (!name || !phone || !rfid || !vehicle || !slot) {
                alert("Please fill in all fields.");
                return;
            }

            try {

                const response = await fetch("/register", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        name: name,
                        phone: phone,
                        rfid: rfid,
                        vehicle: vehicle,
                        slot: slot
                    })
                });

                const result = await response.json();

                if (!response.ok) {
                    alert(result.message || "Registration failed.");

                    await loadSlotStatus();
                    return;
                }

                alert("Registration Successful! User saved in MySQL.");

                // Update slot display from MySQL
                await loadSlotStatus();

                // Add entry to logs
                const logsTable = document.getElementById("logsTable");

                if (logsTable) {

                    logsTable.innerHTML = "";

                    const newRow = logsTable.insertRow();

                    newRow.innerHTML = `
                        <td></td>
                        <td></td>
                        <td></td>
                        <td>Registration</td>
                    `;

                    newRow.cells[0].textContent = rfid;
                    newRow.cells[1].textContent = vehicle;
                    newRow.cells[2].textContent =
                        new Date().toLocaleString();
                }

                registrationForm.reset();

            } catch (error) {

                console.error("Registration error:", error);

                alert("Unable to connect to server. Please try again.");

            }

        });

    }

});
