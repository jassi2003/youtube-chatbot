document
    .getElementById("send")
    .addEventListener("click", askQuestion);

let currentVideoId = "";

window.addEventListener(
    "message",
    (event) => {

        if (event.data.type === "VIDEO_ID") {

            currentVideoId =
                event.data.videoId;

            console.log(
                "Video ID:",
                currentVideoId
            );
        }
    }
);

async function askQuestion() {

    const question =
        document
        .getElementById("question")
        .value
        .trim();

    if (!question) return;

    const messages =
        document.getElementById("messages");

    messages.innerHTML += `
        <div class="loading">
            Thinking...
        </div>
    `;

    try {

        const response =
            await fetch(
                "http://localhost:8000/ask",
                {
                    method: "POST",
                    headers: {
                        "Content-Type":
                            "application/json"
                    },
                    body: JSON.stringify({
                        videoId: currentVideoId,
                        question
                    })
                }
            );

        const data =
            await response.json();

        document
            .querySelector(".loading")
            ?.remove();

        messages.innerHTML += `
        <div class="user">
            <b>You:</b> ${question}
        </div>

        <div class="bot">
            <b>AI:</b> ${data.answer}
        </div>
        `;

    } catch (error) {

        document
            .querySelector(".loading")
            ?.remove();

        messages.innerHTML += `
        <div class="error">
            Error contacting server
        </div>
        `;

        console.error(error);
    }

    messages.scrollTop =
        messages.scrollHeight;
}