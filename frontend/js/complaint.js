let map = null;
let marker = null;

document.addEventListener("DOMContentLoaded", () => {
    const token = getToken();
    if (!token) {
        const goLogin = confirm(
            "You need to login or register before submitting a complaint.\n\nClick OK to Login/Register."
        );
        if (goLogin) {
            window.location.href = "login.html?redirect=complaint";
        } else {
            window.location.href = "index.html";
        }
        return;
    }

    initLocationMap();
    initFileUploadLabel();
    initVoiceComplaintHandlers();
});

let voiceAudioBlob = null;
let speechRecognizer = null;
let isRecordingVoice = false;
let mediaStream = null;
let mediaRecorder = null;
let audioChunks = [];
let voiceTimerInterval = null;
let voiceStartTime = 0;
let webSpeechTranscript = "";

function initVoiceComplaintHandlers() {
    const recordBtn = document.getElementById("recordVoiceBtn");
    const voiceInput = document.getElementById("voiceAudioInput");
    const voiceStatus = document.getElementById("voiceStatus");
    const timerBadge = document.getElementById("voiceTimerBadge");
    const timerEl = document.getElementById("voiceTimer");
    const descArea = document.getElementById("description");
    const langSelect = document.getElementById("languageSelect");
    const previewContainer = document.getElementById("transcriptPreviewContainer");
    const transcriptTextarea = document.getElementById("transcriptTextarea");
    const transcriptLangBadge = document.getElementById("transcriptLangBadge");
    const useTranscriptBtn = document.getElementById("useTranscriptBtn");
    const appendTranscriptBtn = document.getElementById("appendTranscriptBtn");
    const clearTranscriptBtn = document.getElementById("clearTranscriptBtn");

    // Action handlers for transcript preview card
    if (useTranscriptBtn) {
        useTranscriptBtn.addEventListener("click", () => {
            if (transcriptTextarea && descArea) {
                descArea.value = transcriptTextarea.value.trim();
                setStatus("✅ Complaint description updated with transcript.", "success");
            }
        });
    }

    if (appendTranscriptBtn) {
        appendTranscriptBtn.addEventListener("click", () => {
            if (transcriptTextarea && descArea) {
                const existing = descArea.value.trim();
                const newText = transcriptTextarea.value.trim();
                if (newText) {
                    descArea.value = existing ? `${existing}\n\n${newText}` : newText;
                    setStatus("✅ Transcript appended to complaint description.", "success");
                }
            }
        });
    }

    if (clearTranscriptBtn) {
        clearTranscriptBtn.addEventListener("click", () => {
            if (transcriptTextarea) transcriptTextarea.value = "";
            if (previewContainer) previewContainer.style.display = "none";
            if (voiceStatus) voiceStatus.textContent = "";
        });
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    const setStatus = (msg, type = "info") => {
        if (!voiceStatus) return;
        voiceStatus.style.display = "block";
        if (type === "error") {
            voiceStatus.style.color = "var(--red-600)";
        } else if (type === "success") {
            voiceStatus.style.color = "var(--green-700)";
        } else if (type === "warning") {
            voiceStatus.style.color = "#d97706";
        } else {
            voiceStatus.style.color = "var(--blue-600)";
        }
        voiceStatus.textContent = msg;
    };

    const showTranscript = (text, langCode = "") => {
        if (transcriptTextarea) transcriptTextarea.value = text;
        if (previewContainer) previewContainer.style.display = "block";
        if (transcriptLangBadge) {
            transcriptLangBadge.textContent = langCode ? `Lang: ${langCode.toUpperCase()}` : "Transcript Ready";
        }
        // Auto-populate description textarea if empty
        if (descArea && text) {
            const existing = descArea.value.trim();
            if (!existing) {
                descArea.value = text;
            }
        }
    };

    const MAX_RECORDING_SECONDS = 60;

    const startTimer = () => {
        voiceStartTime = Date.now();
        if (timerEl) timerEl.textContent = "00:00";
        if (timerBadge) timerBadge.style.display = "inline-flex";
        clearInterval(voiceTimerInterval);
        voiceTimerInterval = setInterval(() => {
            const elapsed = Math.floor((Date.now() - voiceStartTime) / 1000);
            const mins = String(Math.floor(elapsed / 60)).padStart(2, "0");
            const secs = String(elapsed % 60).padStart(2, "0");
            if (timerEl) timerEl.textContent = `${mins}:${secs}`;

            if (elapsed >= MAX_RECORDING_SECONDS && recordingState === "RECORDING") {
                recordingState = "PROCESSING";
                resetRecordBtnUI();
                setStatus("⌛ Recording limit (60s) reached. Processing audio...", "warning");
                if (mediaRecorder && mediaRecorder.state !== "inactive") {
                    try { mediaRecorder.stop(); } catch (e) {}
                }
            }
        }, 1000);
    };

    const stopTimer = () => {
        clearInterval(voiceTimerInterval);
        if (timerBadge) timerBadge.style.display = "none";
    };

    let recordingState = "IDLE";

    function releaseMicrophoneStream() {
        if (mediaStream) {
            try {
                mediaStream.getTracks().forEach((track) => {
                    try { track.stop(); } catch (e) {}
                });
            } catch (e) {}
            mediaStream = null;
        }
    }

    window.addEventListener("pagehide", releaseMicrophoneStream);
    window.addEventListener("beforeunload", releaseMicrophoneStream);

    const resetRecordBtnUI = () => {
        stopTimer();
        if (recordBtn) {
            recordBtn.className = "btn small btn-danger";
            recordBtn.innerHTML = `
                <svg class="icon-svg" viewBox="0 0 24 24"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>
                <span>Start Recording</span>
            `;
        }
    };

    if (recordBtn) {
        recordBtn.addEventListener("click", async () => {
            if (recordingState === "RECORDING") {
                recordingState = "PROCESSING";
                resetRecordBtnUI();
                setStatus("⌛ Processing audio...", "info");

                if (mediaRecorder && mediaRecorder.state !== "inactive") {
                    try { mediaRecorder.stop(); } catch (e) {}
                }
                return;
            }

            if (recordingState === "REQUESTING_PERMISSION" || recordingState === "PROCESSING") {
                return;
            }

            recordingState = "REQUESTING_PERMISSION";
            releaseMicrophoneStream();

            try {
                mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
            } catch (err) {
                recordingState = "IDLE";
                releaseMicrophoneStream();
                console.warn("Microphone permission info:", err);
                if (err.name === "NotAllowedError" || err.name === "PermissionDeniedError") {
                    setStatus("Microphone permission is blocked. Please allow microphone access.", "error");
                } else if (err.name === "NotFoundError" || err.name === "DevicesNotFoundError") {
                    setStatus("No microphone detected. Try uploading an audio file instead.", "error");
                } else {
                    setStatus("Your browser does not support live speech recognition. Try uploading an audio file instead.", "error");
                }
                return;
            }

            audioChunks = [];

            try {
                let options = {};
                if (typeof MediaRecorder !== "undefined") {
                    if (MediaRecorder.isTypeSupported("audio/webm;codecs=opus")) {
                        options = { mimeType: "audio/webm;codecs=opus" };
                    } else if (MediaRecorder.isTypeSupported("audio/webm")) {
                        options = { mimeType: "audio/webm" };
                    } else if (MediaRecorder.isTypeSupported("audio/mp4")) {
                        options = { mimeType: "audio/mp4" };
                    } else if (MediaRecorder.isTypeSupported("audio/ogg")) {
                        options = { mimeType: "audio/ogg" };
                    }
                }

                mediaRecorder = new MediaRecorder(mediaStream, options);

                mediaRecorder.ondataavailable = (e) => {
                    if (e.data && e.data.size > 0) {
                        audioChunks.push(e.data);
                    }
                };

                mediaRecorder.onstop = async () => {
                    releaseMicrophoneStream();
                    const durationSec = voiceStartTime ? ((Date.now() - voiceStartTime) / 1000).toFixed(1) : "0";

                    if (!audioChunks || audioChunks.length === 0) {
                        recordingState = "IDLE";
                        setStatus("Audio was recorded, but speech could not be recognized. Please try again.", "warning");
                        resetRecordBtnUI();
                        return;
                    }

                    const mimeType = mediaRecorder.mimeType || "audio/webm";
                    const audioBlob = new Blob(audioChunks, { type: mimeType });

                    console.log(`[Voice Audio Dev Log] MIME: ${mimeType} | Size: ${audioBlob.size} bytes | Duration: ${durationSec}s | Filename: recorded_voice.webm`);

                    if (audioBlob.size < 100) {
                        recordingState = "IDLE";
                        setStatus("Audio was recorded, but speech could not be recognized. Please try again.", "warning");
                        resetRecordBtnUI();
                        return;
                    }

                    await sendAudioToBackend(audioBlob, "recorded_voice.webm");
                    recordingState = "IDLE";
                    resetRecordBtnUI();
                };

                mediaRecorder.start(250);
                recordingState = "RECORDING";

                recordBtn.className = "btn small btn-secondary";
                recordBtn.innerHTML = `
                    <svg class="icon-svg" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>
                    <span>Stop Recording</span>
                `;
                startTimer();
                setStatus("🔴 Listening... Speak clearly into your microphone.", "info");

            } catch (recErr) {
                recordingState = "IDLE";
                releaseMicrophoneStream();
                console.error("MediaRecorder setup error:", recErr);
                setStatus("Your browser does not support live speech recognition. Try uploading an audio file instead.", "error");
            }
        });
    }

    if (uploadAudioBtn) {
        uploadAudioBtn.addEventListener("click", () => {
            if (voiceInput) voiceInput.click();
        });
    }

    if (voiceInput) {
        voiceInput.addEventListener("change", async () => {
            if (!voiceInput.files || !voiceInput.files[0]) return;
            const file = voiceInput.files[0];
            console.log(`[Voice Upload Dev Log] File: ${file.name} | Size: ${file.size} bytes | Type: ${file.type}`);
            await sendAudioToBackend(file, file.name);
        });
    }

    // Send Audio File or Blob to Django API Endpoint
    async function sendAudioToBackend(fileOrBlob, filename = "audio.wav") {
        console.log(`[Voice API Request] Endpoint: POST /api/grievances/transcribe/ | Filename: ${filename} | Size: ${fileOrBlob.size} bytes`);
        setStatus(`Transcribing...`, "info");

        const selectedLang = typeof getCurrentLanguage === "function" ? getCurrentLanguage() : "auto";
        const formData = new FormData();
        formData.append("audio", fileOrBlob, filename);
        formData.append("language", selectedLang);

        try {
            const token = getToken();
            const res = await fetch(`${API_BASE_URL}/grievances/transcribe/`, {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`
                },
                body: formData
            });

            const data = await res.json();

            if (res.ok && data.success && data.transcript) {
                showTranscript(data.transcript, data.language || selectedLang);
                setStatus("✅ Transcript ready", "success");
            } else {
                const errMsg = (data && data.error) ? data.error : "Audio was recorded, but speech could not be recognized. Please try again.";
                setStatus(errMsg, "error");
            }
        } catch (err) {
            console.error("Audio transcription error:", err);
            setStatus("Speech service is unavailable. You can type the complaint manually.", "error");
        }
    }
}

function initLocationMap() {
    const mapEl = document.getElementById("mapPicker");
    if (!mapEl || typeof L === "undefined") return;

    // Default center (Bhubaneswar/New Delhi regional center)
    const defaultLat = 20.2961;
    const defaultLng = 85.8245;

    map = L.map("mapPicker").setView([defaultLat, defaultLng], 12);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: "© OpenStreetMap contributors"
    }).addTo(map);

    map.on("click", (e) => {
        const lat = parseFloat(e.latlng.lat.toFixed(6));
        const lng = parseFloat(e.latlng.lng.toFixed(6));
        setLocationMarker(lat, lng, "Selected on Map");
    });

    const geoBtn = document.getElementById("useGeoBtn");
    if (geoBtn) {
        geoBtn.addEventListener("click", () => {
            if (!navigator.geolocation) {
                alert("Geolocation is not supported by your browser.");
                return;
            }

            geoBtn.textContent = "⌛ Detecting location...";
            navigator.geolocation.getCurrentPosition(
                (pos) => {
                    const lat = parseFloat(pos.coords.latitude.toFixed(6));
                    const lng = parseFloat(pos.coords.longitude.toFixed(6));
                    map.setView([lat, lng], 15);
                    setLocationMarker(lat, lng, "Current Device Location");
                    geoBtn.textContent = "📍 Location Detected";
                    setTimeout(() => { geoBtn.textContent = "📍 Use My Current Location"; }, 3000);
                },
                (err) => {
                    console.warn("Geolocation error:", err);
                    alert("Could not detect location. Please click on the map to set location manually.");
                    geoBtn.textContent = "📍 Use My Current Location";
                },
                { enableHighAccuracy: true, timeout: 10000 }
            );
        });
    }
}

function setLocationMarker(lat, lng, labelText) {
    document.getElementById("latitude").value = lat;
    document.getElementById("longitude").value = lng;

    const statusEl = document.getElementById("locationStatus");
    if (statusEl) {
        statusEl.style.background = "#e0f2fe";
        statusEl.style.color = "#0369a1";
        statusEl.innerHTML = `✅ <b>Location set (${labelText}):</b> Lat ${lat}, Lng ${lng}`;
    }

    if (marker) {
        marker.setLatLng([lat, lng]);
    } else if (map) {
        marker = L.marker([lat, lng], { draggable: true }).addTo(map);
        marker.on("dragend", (event) => {
            const position = marker.getLatLng();
            const newLat = parseFloat(position.lat.toFixed(6));
            const newLng = parseFloat(position.lng.toFixed(6));
            setLocationMarker(newLat, newLng, "Moved Marker");
        });
    }
}

function initFileUploadLabel() {
    const fileInput = document.getElementById("evidence");
    const fileNameEl = document.getElementById("fileName");
    if (fileInput && fileNameEl) {
        fileInput.addEventListener("change", () => {
            if (fileInput.files && fileInput.files[0]) {
                const file = fileInput.files[0];
                fileNameEl.style.display = "flex";
                fileNameEl.innerHTML = `
                    <div style="display:flex; align-items:center; gap:10px;">
                        <svg class="icon-svg" style="color:var(--blue-600);" viewBox="0 0 24 24"><path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><polyline points="13 2 13 9 20 9"/></svg>
                        <div>
                            <strong style="display:block; font-size:13px; color:var(--navy-900);">${escapeHtml(file.name)}</strong>
                            <small style="color:var(--slate-500); font-size:11px;">${(file.size / 1024 / 1024).toFixed(2)} MB</small>
                        </div>
                    </div>
                    <button type="button" onclick="clearSelectedFile()" class="btn small btn-secondary" style="color:var(--red-600); border:none; background:transparent; cursor:pointer;">Remove</button>
                `;
            } else {
                fileNameEl.style.display = "none";
            }
        });
    }
}

function clearSelectedFile() {
    const fileInput = document.getElementById("evidence");
    const fileNameEl = document.getElementById("fileName");
    if (fileInput) fileInput.value = "";
    if (fileNameEl) {
        fileNameEl.style.display = "none";
        fileNameEl.innerHTML = "";
    }
}

const form = document.getElementById("complaintForm");

if (form) {
    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const submitBtn = document.getElementById("submitBtn");
        const title = document.getElementById("title").value.trim();
        const description = document.getElementById("description").value.trim();
        const address = document.getElementById("locationAddress") ? document.getElementById("locationAddress").value.trim() : "";
        const latitude = document.getElementById("latitude") ? document.getElementById("latitude").value : "";
        const longitude = document.getElementById("longitude") ? document.getElementById("longitude").value : "";
        const fileInput = document.getElementById("evidence");
        const msgEl = document.getElementById("complaintMessage");

        if (!description) {
            alert("Detailed description is required.");
            return;
        }

        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = `⌛ Submitting...`;
        }

        if (msgEl) {
            msgEl.style.color = "var(--blue-600)";
            msgEl.textContent = "Submitting grievance to server...";
        }

        const langSelect = document.getElementById("languageSelect");
        const language = langSelect ? langSelect.value : "auto";
        const privacyEl = document.querySelector('input[name="privacySelect"]:checked');
        const privacy = privacyEl ? privacyEl.value : "PUBLIC";

        try {
            let res;
            if (fileInput && fileInput.files && fileInput.files[0]) {
                const formData = new FormData();
                formData.append("title", title);
                formData.append("description", description);
                formData.append("privacy", privacy);
                if (language && language !== "auto") formData.append("language", language);
                if (address) formData.append("address", address);
                if (latitude) formData.append("latitude", latitude);
                if (longitude) formData.append("longitude", longitude);
                formData.append("file", fileInput.files[0]);

                const token = getToken();
                const uploadRes = await fetch(`${API_BASE_URL}/grievances/`, {
                    method: "POST",
                    headers: {
                        "Authorization": `Bearer ${token}`
                    },
                    body: formData
                });
                const data = await uploadRes.json();
                res = { ok: uploadRes.ok, status: uploadRes.status, data };
            } else {
                res = await apiFetch("/grievances/", {
                    method: "POST",
                    body: {
                        title: title,
                        description: description,
                        privacy: privacy,
                        language: (language && language !== "auto") ? language : undefined,
                        address: address,
                        latitude: latitude || null,
                        longitude: longitude || null
                    }
                });
            }

            if (res.ok && res.data.id) {
                const grievanceId = res.data.id;
                const grievanceNum = res.data.grievance_number || `GRV-${grievanceId}`;

                if (msgEl) {
                    msgEl.innerHTML = `
                        <div style="background: var(--green-50); border: 1px solid var(--green-100); border-radius: var(--radius-md); padding: 18px; color: var(--green-700); margin-top: 10px;">
                            <h4 style="margin: 0 0 6px 0; color: var(--green-700); font-size: 15px; font-weight:700;">Grievance Submitted Successfully</h4>
                            <p style="margin: 0 0 14px 0; font-size: 13px;">Your reference code is <strong>${grievanceNum}</strong>.</p>
                            <div style="display: flex; gap: 10px; flex-wrap: wrap;">
                                <a href="track.html?id=${encodeURIComponent(grievanceNum)}" class="btn small btn-success">Track Grievance</a>
                                <button type="button" onclick="navigator.clipboard.writeText('${grievanceNum}'); alert('Grievance ID ${grievanceNum} copied to clipboard!');" class="btn small btn-secondary">Copy ID</button>
                            </div>
                        </div>
                    `;
                }

                // Trigger AI Analysis endpoint
                try {
                    const aiRes = await apiFetch(`/grievances/${grievanceId}/analyze/`, {
                        method: "POST"
                    });

                    if (aiRes.ok && aiRes.data) {
                        const aiData = aiRes.data;
                        const deptEl = document.getElementById("aiDept");
                        const prioEl = document.getElementById("aiPriority");
                        const confEl = document.getElementById("aiConfidence");
                        const sumEl = document.getElementById("aiSummary");

                        if (deptEl) deptEl.textContent = aiData.department_name || aiData.department || "Categorized by AI";
                        if (prioEl) {
                            prioEl.textContent = (aiData.priority || "MEDIUM").toUpperCase();
                            prioEl.className = `badge ${(aiData.priority || "medium").toLowerCase()}`;
                        }
                        if (confEl) {
                            const conf = aiData.confidence ? Math.round(aiData.confidence * 100) : 90;
                            confEl.textContent = `${conf}%`;
                        }
                        if (sumEl) sumEl.textContent = aiData.summary || aiData.core_issue || "AI analysis completed.";
                    }
                } catch (aiErr) {
                    console.warn("AI analysis call error:", aiErr);
                }

            } else {
                if (msgEl) {
                    msgEl.style.color = "var(--red-600)";
                    msgEl.textContent = res.data.detail || res.data.error || "Submission failed.";
                }
            }
        } catch (error) {
            console.error("Submission error:", error);
            if (msgEl) {
                msgEl.style.color = "var(--red-600)";
                msgEl.textContent = "Cannot connect to server.";
            }
        } finally {
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = `Submit Grievance`;
            }
        }
    });
}