/**
 * My Bookings - Dynamic Loader
 * Simulates React's useEffect behavior for page-load data fetching.
 */
(function () {
  "use strict";

  // Elements
  const loadingEl = document.getElementById("bookingsLoading");
  const containerEl = document.getElementById("bookingsContainer");
  const emptyStateEl = document.getElementById("noBookingsEver");

  const grids = {
    upcoming: document.getElementById("upcomingGrid"),
    completed: document.getElementById("completedGrid"),
    cancelled: document.getElementById("cancelledGrid"),
  };

  const counts = {
    upcoming: document.getElementById("upcomingCount"),
    completed: document.getElementById("completedCount"),
    cancelled: document.getElementById("cancelledCount"),
  };

  const empties = {
    upcoming: document.getElementById("upcomingEmpty"),
    completed: document.getElementById("completedEmpty"),
    cancelled: document.getElementById("cancelledEmpty"),
  };

  /**
   * Main entry point (useEffect equivalent)
   */
  async function init() {
    console.log("🚀 Initializing Bookings Page...");
    if (!window.BOOKINGS_CONFIG) {
      console.error("❌ BOOKINGS_CONFIG not found.");
      return;
    }

    showLoading(true);

    try {
      const bookings = await fetchBookings();
      console.log("📦 API Response:", bookings);
      
      renderBookings(bookings);
    } catch (error) {
      console.error("❌ Error fetching bookings:", error);
      showError("Failed to load bookings. Please try again later.");
    } finally {
      showLoading(false);
    }
  }

  /**
   * Fetch data from API
   */
  async function fetchBookings() {
    const { apiUrl, initialQuery, initialStatus } = window.BOOKINGS_CONFIG;
    
    // Construct URL with search params
    const url = new URL(apiUrl, window.location.origin);
    if (initialQuery) url.searchParams.set("q", initialQuery);
    if (initialStatus) url.searchParams.set("status", initialStatus);

    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
    
    const data = await response.json();
    return data.bookings || [];
  }

  /**
   * Render bookings into categorized grids
   */
  function renderBookings(bookings) {
    const categorized = {
      upcoming: bookings.filter(b => ["Pending", "Accepted"].includes(b.status)),
      completed: bookings.filter(b => b.status === "Completed"),
      cancelled: bookings.filter(b => b.status === "Cancelled"),
    };

    const totalCount = bookings.length;
    
    if (totalCount === 0) {
      containerEl.classList.add("d-none");
      emptyStateEl.classList.remove("d-none");
      return;
    }

    containerEl.classList.remove("d-none");
    emptyStateEl.classList.add("d-none");

    Object.keys(categorized).forEach(key => {
      const list = categorized[key];
      const grid = grids[key];
      const countEl = counts[key];
      const emptyEl = empties[key];

      countEl.textContent = list.length;
      grid.innerHTML = "";

      if (list.length === 0) {
        grid.classList.add("d-none");
        emptyEl.classList.remove("d-none");
      } else {
        grid.classList.remove("d-none");
        emptyEl.classList.add("d-none");
        list.forEach(booking => {
          grid.appendChild(createBookingCard(booking, key));
        });
      }
    });
  }

  /**
   * Create a booking card element
   */
  function createBookingCard(booking, category) {
    const card = document.createElement("div");
    card.className = "booking-card";
    
    const { providerUrlBase, reviewUrlBase, cancelUrlBase } = window.BOOKINGS_CONFIG;
    
    const canCancel = category === "upcoming" && booking.status === "Pending";
    const canReview = category === "completed";

    card.innerHTML = `
      <div class="booking-card-top">
        <div class="provider-avatar">
          ${booking.provider_image ? `<img src="${booking.provider_image}" alt="">` : `<div class="avatar-fallback">${booking.provider_name[0] || "S"}</div>`}
        </div>
        
        <div class="booking-main">
          <div class="booking-title-row">
            <div>
              <h3 class="booking-service">${booking.service_name}</h3>
              <div class="booking-provider">
                <i class="bi bi-person-badge"></i>
                ${booking.provider_name}
              </div>
            </div>
            <div class="booking-badge-wrap">
              <span class="booking-status-label">Booking Status</span>
              <span class="status-badge status-${booking.status.toLowerCase()}">
                ${booking.status}
              </span>
            </div>
          </div>

          <div class="booking-meta-grid">
            <div class="meta-item">
              <div class="meta-label"><i class="bi bi-calendar3"></i> Date & Time</div>
              <div class="meta-value">${booking.booking_date}</div>
              <div class="meta-sub">${booking.booking_time}</div>
            </div>
            <div class="meta-item">
              <div class="meta-label"><i class="bi bi-geo-alt"></i> Location</div>
              <div class="meta-value">${booking.location || "N/A"}</div>
            </div>
            <div class="meta-item">
              <div class="meta-label"><i class="bi bi-currency-rupee"></i> Price</div>
              <div class="meta-value">₹${booking.price}</div>
            </div>
          </div>

          <div class="booking-actions">
            <a href="${providerUrlBase}${booking.provider_id}/" class="btn-ghost">
              View Provider
            </a>
            ${canCancel ? `<button class="btn btn-outline-danger btn-sm cancel-btn" data-id="${booking.booking_id}">Cancel</button>` : ""}
            ${canReview ? `<a href="${reviewUrlBase}${booking.provider_id}/" class="btn btn-primary btn-sm">Leave Review</a>` : ""}
          </div>
        </div>
      </div>
    `;

    // Add event listener for cancel button
    const cancelBtn = card.querySelector(".cancel-btn");
    if (cancelBtn) {
      cancelBtn.addEventListener("click", () => handleCancel(booking.booking_id));
    }

    return card;
  }

  async function handleCancel(id) {
    if (!confirm("Are you sure you want to cancel this booking?")) return;
    
    try {
      const response = await fetch(`${window.BOOKINGS_CONFIG.cancelUrlBase}${id}/cancel/`, {
        method: "POST",
        headers: {
          "X-CSRFToken": getCookie("csrftoken"),
          "Content-Type": "application/json"
        }
      });
      if (response.ok) {
        init(); // Refresh
      } else {
        alert("Failed to cancel booking.");
      }
    } catch (e) {
      console.error(e);
    }
  }

  function showLoading(show) {
    if (show) {
      loadingEl.classList.remove("d-none");
      containerEl.classList.add("d-none");
      emptyStateEl.classList.add("d-none");
    } else {
      loadingEl.classList.add("d-none");
    }
  }

  function showError(msg) {
    loadingEl.innerHTML = `<div class="alert alert-danger">${msg}</div>`;
    loadingEl.classList.remove("d-none");
  }

  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
      const cookies = document.cookie.split(";");
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === (name + "=")) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }

  // Run on load
  document.addEventListener("DOMContentLoaded", init);

})();
