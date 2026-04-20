async function uploadImage() {
    const fileInput = document.getElementById('imageInput');
    const resultSection = document.getElementById('resultSection');
    const loader = document.getElementById('loader');

    if (fileInput.files.length === 0) {
        alert("Please select an image first!");
        return;
    }

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    // Show loader, hide old results
    loader.classList.remove('hidden');
    resultSection.classList.add('hidden');

    try {
        const response = await fetch('http://localhost:5000/scan', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            document.getElementById('rawText').innerText = data.raw_text;
            document.getElementById('interpretation').innerText = data.interpretation;
            resultSection.classList.remove('hidden');
        } else {
            alert("Error: " + data.error);
        }
    } catch (error) {
        console.error("Error:", error);
        alert("Could not connect to the backend. Is app.py running?");
    } finally {
        loader.classList.add('hidden');
    }
}