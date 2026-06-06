console.log("JS LOADED");

/* ---------- PAGE PROTECTION ---------- */
const isLoginPage = window.location.pathname.includes("login.html");

if (!localStorage.getItem("user_id") && !isLoginPage) {
  window.location.href = "login.html";
}

/* ---------- LOAD ROOMS ---------- */
async function loadRooms() {
  let res = await fetch("http://127.0.0.1:5000/rooms");
  let data = await res.json();

  let html = "";
  data.forEach(r => {
    html += `<button onclick="loadSlots(${r[0]})">${r[1]}</button>`;
  });

  document.getElementById("rooms").innerHTML = html;
}

/* ---------- LOAD SLOTS ---------- */
async function loadSlots(room_id) {
  let res = await fetch(`http://127.0.0.1:5000/slots/${room_id}`);
  let data = await res.json();

  let html = "";
  data.forEach(s => {
    if (s[3] == 0) {
      html += `<button onclick="book(${s[0]})">${s[2]}</button>`;
    } else {
      html += `<button disabled>${s[2]} (Booked)</button>`;
    }
  });

  document.getElementById("slots").innerHTML = html;
}

/* ---------- BOOK SLOT ---------- */
async function book(slot_id) {
  let user_id = localStorage.getItem("user_id");

  let res = await fetch("http://127.0.0.1:5000/book", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ slot_id, user_id })
  });

  let data = await res.json();

  alert(data.message || data.error);

  loadHistory();   // refresh history
  loadRooms();     // optional UI refresh
}

/* ---------- LOAD USER HISTORY ---------- */
async function loadHistory() {
  let user_id = localStorage.getItem("user_id");

  let res = await fetch(`http://127.0.0.1:5000/history/${user_id}`);
  let data = await res.json();

  let html = "";

  if (data.length === 0) {
    html = "No bookings yet";
  } else {
    data.forEach(b => {
      html += `
        <div>
          🏟️ ${b[1]} | ⏰ ${b[2]}
          <button onclick="cancelBooking(${b[0]})" style="background:red; margin-left:10px;">
            ❌ Cancel
          </button>
        </div>
      `;
    });
  }

  document.getElementById("history").innerHTML = html;
}

/* ---------- CANCEL BOOKING ---------- */
async function cancelBooking(booking_id) {
  let confirmCancel = confirm("Cancel this booking?");
  if (!confirmCancel) return;

  let res = await fetch(`http://127.0.0.1:5000/cancel/${booking_id}`, {
    method: "DELETE"
  });

  let data = await res.json();

  alert(data.message || data.error);

  loadHistory();
  loadRooms();
}

/* ---------- LOGIN ---------- */
function login() {
  console.log("LOGIN CLICKED");

  let email = document.getElementById("email").value;
  let password = document.getElementById("password").value;

  fetch("http://127.0.0.1:5000/login", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ email, password })
  })
  .then(res => res.json())
  .then(data => {
    console.log(data);

    if (data.user_id) {
      // Save user info
      localStorage.setItem("user_id", data.user_id);
      localStorage.setItem("name", data.name);
      localStorage.setItem("role", data.role);

      // Redirect based on role
      if (data.role === "admin") {
        window.location.href = "admin.html";
      } else {
        window.location.href = "index.html";
      }

    } else {
      alert(data.error);
    }
  })
  .catch(err => {
    console.error(err);
    alert("Backend not connected");
  });
}

/* ---------- REGISTER ---------- */
function register() {
  let email = document.getElementById("email").value;
  let password = document.getElementById("password").value;

  fetch("http://127.0.0.1:5000/register", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      name: "Student",
      email,
      password
    })
  })
  .then(res => res.json())
  .then(data => alert(data.message || data.error));
}

/* ---------- LOGOUT ---------- */
function logout() {
  localStorage.clear();
  window.location.href = "login.html";
}

async function loadAllBookings() {
  console.log("ADMIN BUTTON CLICKED");

  let res = await fetch("http://127.0.0.1:5000/all_bookings");
  let data = await res.json();

  console.log(data);

  let html = "";

  if (data.length === 0) {
    html = "No bookings found";
  } else {
    data.forEach(b => {
      html += `
        <div style="margin:10px 0; padding:10px; background:#1e293b; border-radius:8px;">
          👤 ${b[1]} | 🏟 ${b[2]} | ⏰ ${b[3]}
          <button onclick="cancelBooking(${b[0]})" style="background:red; margin-left:10px;">
            ❌ Cancel
          </button>
        </div>
      `;
    });
  }

  document.getElementById("bookings").innerHTML = html;
}


async function addRoom() {
  let name = document.getElementById("roomName").value;

  let res = await fetch("http://127.0.0.1:5000/add_room", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ name })
  });

  let data = await res.json();
  alert(data.message || data.error);

  loadRooms(); // 🔥 auto refresh
}

async function addSlot() {
  let room_id = document.getElementById("roomSelect").value;
  let time = document.getElementById("slotTime").value;

  let res = await fetch("http://127.0.0.1:5000/add_slot", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ room_id, time })
  });

  let data = await res.json();
  alert(data.message || data.error);
}

async function addEquipment() {
  let room_id = document.getElementById("eqRoomSelect").value;
  let name = document.getElementById("eqName").value;
  let quantity = document.getElementById("eqQty").value;

  let res = await fetch("http://127.0.0.1:5000/add_equipment", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ room_id, name, quantity })
  });

  let data = await res.json();
  alert(data.message || data.error);
}

async function loadRoomDropdowns() {
  let res = await fetch("http://127.0.0.1:5000/rooms");
  let data = await res.json();

  let html = "";

  data.forEach(r => {
    html += `<option value="${r[0]}">${r[1]}</option>`;
  });

  document.getElementById("roomSelect").innerHTML = html;
  document.getElementById("eqRoomSelect").innerHTML = html;
}

window.onload = function () {
  loadRoomDropdowns();
};