fetch("api/hello")
    .then(r => r.json())
    .then(data => {
        document.getElementById("msg").textContent = data.message;
    });