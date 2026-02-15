const form = document.getElementById("upload-form");
const resultsList = document.getElementById("results-list");
const statusEl = document.getElementById("status");
const resumeInput = document.getElementById("resume");
const resumeSelect = document.getElementById("resume_select");
const categorySelect = document.getElementById("category");

const setStatus = (message) => {
  statusEl.textContent = message;
};

const renderResults = (results) => {
  resultsList.innerHTML = "";
  if (!results.length) {
    resultsList.innerHTML = "<p>No matches found.</p>";
    return;
  }
  results.forEach((item) => {
    const card = document.createElement("div");
    card.className = "job-card";
    const reasons = item.match_reasons
      .map((reason) => `<li>${reason}</li>`)
      .join("");
    const skillTags = (item.skill_matches || [])
      .slice(0, 6)
      .map((skill) => `<span class="tag">${skill}</span>`)
      .join("");
    card.innerHTML = `
      <div class="job-header">
        <div>
          <div class="job-title">${item.job_title}</div>
          <div class="job-company">${item.company || "未知公司"}</div>
        </div>
        <div class="job-score">${item.match_score.toFixed(1)}</div>
      </div>
      <div class="job-meta">
        <span>${item.location || "地点未知"}</span>
        <span class="dot">•</span>
        <span>${item.salary || "薪资面议"}</span>
      </div>
      <div class="job-tags">${skillTags || "<span class='tag ghost'>技能匹配不足</span>"}</div>
      <div class="job-reasons">
        <strong>匹配理由</strong>
        <ul>${reasons}</ul>
      </div>
    `;
    resultsList.appendChild(card);
  });
};

const setResumeOptions = (files) => {
  resumeSelect.innerHTML = "<option value=''>请选择</option>";
  (files || []).forEach((fileName) => {
    const option = document.createElement("option");
    option.value = fileName;
    option.textContent = fileName;
    resumeSelect.appendChild(option);
  });
  if (files && files.length) {
    resumeSelect.value = files[0];
  }
};

const loadUploads = async () => {
  try {
    const response = await fetch("/api/uploads");
    const data = await response.json();
    if (!response.ok) {
      return;
    }
    setResumeOptions(data.files || []);
  } catch (error) {
    // Ignore load failures.
  }
};

const uploadResumes = async () => {
  const files = resumeInput.files;
  if (!files || !files.length) {
    setResumeOptions([]);
    return;
  }
  const formData = new FormData();
  Array.from(files).forEach((file) => {
    formData.append("files", file);
  });
  setStatus("正在上传简历...");
  try {
    const response = await fetch("/api/upload", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();
    if (!response.ok) {
      setStatus(data.error || "上传失败，请重试。");
      return;
    }
    await loadUploads();
    setStatus(`已上传 ${data.files.length} 份简历。`);
  } catch (error) {
    setStatus("上传失败，请检查网络。");
  }
};

resumeInput.addEventListener("change", uploadResumes);

const loadCategories = async () => {
  try {
    const response = await fetch("/api/categories");
    const data = await response.json();
    if (!response.ok) {
      return;
    }
    categorySelect.innerHTML = "";
    const labels = data.category_labels || {};
    (data.categories || []).forEach((category) => {
      const option = document.createElement("option");
      option.value = category;
      option.textContent = labels[category] || category;
      categorySelect.appendChild(option);
    });
    if (!categorySelect.options.length) {
      const option = document.createElement("option");
      option.value = "tech";
      option.textContent = "tech";
      categorySelect.appendChild(option);
    }
  } catch (error) {
    // Keep default if loading fails.
  }
};

loadCategories();
loadUploads();

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const selectedName = resumeSelect.value;
  if (!selectedName) {
    setStatus("请选择要匹配的简历文件。");
    return;
  }
  formData.set("uploaded_name", selectedName);
  setStatus("Matching in progress...");
  resultsList.innerHTML = "";

  try {
    const response = await fetch("/api/match", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();
    if (!response.ok) {
      setStatus(data.error || "Failed to match resume.");
      return;
    }
    setStatus(`Found ${data.results.length} matches.`);
    renderResults(data.results);
  } catch (error) {
    setStatus("Request failed. Please try again.");
  }
});
