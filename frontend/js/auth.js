window.API_URL = window.API_URL || "http://localhost:8000/api";

function hasAccessToken() {
  return document.cookie.split(";").some((cookie) => cookie.trim().startsWith("access_token="));
}

async function fetchMe() {
  if (!hasAccessToken()) return null;
  try {
    const response = await fetch(`${window.API_URL}/auth/me`, {
      method: "GET",
      credentials: "include",
    });
    if (!response.ok) return null;
    return await response.json();
  } catch {
    return null;
  }
}

async function logout() {
  await fetch(`${window.API_URL}/auth/logout`, {
    method: "POST",
    credentials: "include",
  });
}

function getNavLinks() {
  return {
    login: document.querySelector('a[href="/login"]'),
    profile: document.querySelector('a[href="/profile"]'),
    addPublication: document.querySelector('a[href="/publications/new"]'),
  };
}

function ensureLogoutNavLink() {
  let logoutLink = document.getElementById("nav-logout-link");
  if (logoutLink) return logoutLink;

  const profileLink = document.querySelector('a[href="/profile"]');
  if (!profileLink || !profileLink.parentElement) return null;

  const li = document.createElement("li");
  logoutLink = document.createElement("a");
  logoutLink.id = "nav-logout-link";
  logoutLink.href = "#";
  logoutLink.textContent = "Выйти";
  li.appendChild(logoutLink);
  profileLink.parentElement.insertAdjacentElement("afterend", li);
  return logoutLink;
}

async function applyAuthUi() {
  const links = getNavLinks();
  const tokenExists = hasAccessToken();
  const me = tokenExists ? await fetchMe() : null;

  if (links.login) links.login.style.display = tokenExists ? "none" : "inline-block";
  if (links.profile) links.profile.style.display = tokenExists ? "inline-block" : "none";

  const logoutLink = ensureLogoutNavLink();
  if (logoutLink) {
    logoutLink.style.display = tokenExists ? "inline-block" : "none";
    logoutLink.onclick = async (e) => {
      e.preventDefault();
      await logout();
      window.location.href = "/login";
    };
  }

  if (links.addPublication) {
    const isAdmin = !!me && me.role === "admin";
    links.addPublication.style.display = isAdmin ? "inline-block" : "none";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  applyAuthUi();
});
