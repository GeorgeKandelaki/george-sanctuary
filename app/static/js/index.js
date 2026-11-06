const API = "http://188.129.216.15:5000/upload/store_data";
const maxConcurrentRequests = 5;

const uploadForm = document.querySelector(".form");
const fileInput = document.querySelector(".form__file-input");

const chunkPromises = [];

function renderUploadBar(chunks, chunkSize) {}

function splitFile(file, chunkSize = 1024 * 1024) {
  const chunks = [];
  let start = 0;

  while (start < file.size) {
    const end = Math.min(start + chunkSize, file.size);
    const chunk = file.slice(start, end);
    chunks.push(chunk);
    start = end;
  }

  return chunks;
}

async function uploadChunks(chunks, uploadUrl = API) {
  const uploadPromises = chunks.map((chunk, i) => {
    const formData = new FormData();
    formData.append("file", chunk);
    formData.append("chunkIndex", i);
    formData.append("totalChunks", chunks.length);

    return fetch(uploadUrl, {
      method: "POST",
      body: formData,
    });
  });

  await Promise.all(uploadPromises);
}

async function uploadChunksWithRetries(
  chunks,
  file,
  id = Date.now().toString(36) +
    Math.random().toString(36).substring(2, 12).padStart(12, 0),
  uploadUrl = API,
  retries = 3,
) {
  const uploadPromises = [];

  for (let i = 0; i < chunks.length; i++) {
    for (let attempt = 1; attempt <= retries; attempt++) {
      try {
        const formData = new FormData();

        formData.append("fileId", id);
        formData.append("filename", file.name);
        formData.append("chunk", chunks[i]);
        formData.append("chunkIndex", i);
        formData.append("totalChunks", chunks.length);

        if ((i + 1) % maxConcurrentRequests == 0 && i != 0) {
          uploadPromises[i] = fetch(uploadUrl, {
            method: "POST",
            body: formData,
          });

          await Promise.all(
            uploadPromises.slice(i + 1 - maxConcurrentRequests, i + 1),
          );
        } else {
          uploadPromises[i] = fetch(uploadUrl, {
            method: "POST",
            body: formData,
          });
        }

        if (i == chunks.length - 1) {
          await Promise.all(
            uploadPromises.slice(
              i + 1 - ((i + 1) % maxConcurrentRequests),
              i + 1,
            ),
          );
        }

        break; // Exit the retry loop if successful
      } catch (err) {
        if (attempt === retries) throw err;
        console.log(`Retrying chunk ${i}, attempt ${attempt}`);
      }
    }
  }
}

uploadForm.addEventListener("submit", (e) => {
  e.preventDefault();

  for (const file of fileInput.files) {
    const chunks = splitFile(file);
    uploadChunksWithRetries(chunks, file);
  }
});
