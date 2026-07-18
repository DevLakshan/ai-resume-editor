// Point this at wherever your backend actually runs.
// See server_example.py for a Flask server that exposes this route.
const API_URL = "/api/tailor";

const form = document.getElementById("tailor-form");
const submitBtn = document.getElementById("submit-btn");
const outputSection = document.getElementById("output-section");
const outputStatus = document.getElementById("output-status");
const outputResume = document.getElementById("output-resume");
const outputGapsCard = document.getElementById("output-gaps-card");
const outputGaps = document.getElementById("output-gaps");

// Splits the model's raw text into the main resume body and the
// "Missing Skills / Gaps to Address" section, if the model included one.
function splitTailoredText(raw) {
  const marker = /missing skills/i;
  const lines = raw.split("\n");
  const markerIndex = lines.findIndex((line) => marker.test(line));

  if (markerIndex === -1) {
    return { resume: raw.trim(), gaps: "" };
  }

  return {
    resume: lines.slice(0, markerIndex).join("\n").trim(),
    gaps: lines.slice(markerIndex + 1).join("\n").trim(),
  };
}

async function tailorResume(resume, jobDescription) {
  const response = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ resume, job_description: jobDescription }),
  });

  if (!response.ok) {
    const detail = await response.text().catch(() => "");
    throw new Error(`Server returned ${response.status}. ${detail}`);
  }

  const data = await response.json();
  return data.tailored_text;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const resume = document.getElementById("resume").value.trim();
  const jobDescription = document.getElementById("job").value.trim();

  if (!resume || !jobDescription) {
    outputSection.hidden = false;
    outputStatus.textContent = "Fill in both your experience and the job description first.";
    outputStatus.classList.add("is-error");
    outputSection.scrollIntoView({ behavior: "smooth", block: "start" });
    return;
  }

  submitBtn.disabled = true;
  outputSection.hidden = false;
  outputStatus.classList.remove("is-error");
  outputStatus.textContent = "Editing your resume against the job description…";
  outputResume.textContent = "";
  outputGapsCard.hidden = true;
  outputSection.scrollIntoView({ behavior: "smooth", block: "start" });

  try {
    const raw = await tailorResume(resume, jobDescription);
    const { resume: tailored, gaps } = splitTailoredText(raw);

    outputResume.textContent = tailored;
    if (gaps) {
      outputGaps.textContent = gaps;
      outputGapsCard.hidden = false;
    }
    outputStatus.textContent = "Done.";
  } catch (err) {
    outputStatus.textContent = `Couldn't reach the backend: ${err.message}`;
    outputStatus.classList.add("is-error");
  } finally {
    submitBtn.disabled = false;
  }
});
