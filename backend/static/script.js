const form = document.getElementById("career-form");
const resultBox = document.getElementById("result");

form.addEventListener("submit", async function (event) {
  event.preventDefault();

  const userData = {
    skills: document.getElementById("skills").value,
    track: document.getElementById("track").value,
    goal: document.getElementById("goal").value,
    urgency: document.getElementById("urgency").value,
    experience: document.getElementById("experience").value,
  };

  // Make sure nothing is empty
  if (Object.values(userData).some((value) => value.trim() === "")) {
    alert("Please fill in every field.");
    return;
  }

  resultBox.classList.remove("hidden");
  resultBox.innerHTML = "<p>Finding your best path...</p>";

  try {
    const response = await fetch("/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(userData),
    });
    if (!response.ok) {
       throw new Error("Server error");
    }
    const data = await response.json();
    showResult(data);
  } catch (error) {
    resultBox.innerHTML =
      "<p>Could not reach the server. Is uvicorn running?</p>";
  }
});

function makeTags(list) {
  if (list.length === 0) return "<em>none found</em>";
  return list.map((item) => `<span class="tag">${item}</span>`).join("");
}

function showResult(data) {
  resultBox.innerHTML = `
    <h2>${data.role}</h2>
    <p class="score">Match score: ${data.score}%</p>
    <p>${data.reason}</p>
    <p><strong>Skills you already have:</strong><br>${makeTags(data.skills_you_have)}</p>
    <p><strong>Skills to learn next:</strong><br>${makeTags(data.skills_to_learn)}</p>
    <p><strong>Other options:</strong><br>${makeTags(data.alternatives)}</p>
        <div id="ai-box" class="hidden">
      <p><strong>Your personal guide</strong></p>
      <p id="ai-text"></p>
    </div>
  `;
    if (data.ai_explanation) {
    document.getElementById("ai-text").textContent = data.ai_explanation;
    document.getElementById("ai-box").classList.remove("hidden");
  }
}




const resumeInput = document.getElementById("resume");
const resumeStatus = document.getElementById("resume-status");

resumeInput.addEventListener("change", async function () {
  const file = resumeInput.files[0];
  if (!file) return;

  resumeStatus.textContent = "Reading your resume...";

  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await fetch("/extract-skills", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();
    if (!response.ok) {
      resumeStatus.textContent = data.detail || "Could not read this file.";
      return;
    }

    if (data.skills.length === 0) {
      resumeStatus.textContent =
        "No skills found. Please type your skills manually.";
    } else {
      document.getElementById("skills").value = data.skills.join(", ");
      resumeStatus.textContent = `Found ${data.skills.length} skills. Edit them if needed.`;
    }
  } catch (error) {
    resumeStatus.textContent = "Could not read the resume. Is the server running?";
  }
});