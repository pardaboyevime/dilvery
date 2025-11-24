<template>
  <div class="login-container">
    <div class="login-card">
      <h1 class="title">EVOS Admin Login</h1>

      <form @submit.prevent="login" class="login-form">
        <input
          v-model="email"
          type="email"
          placeholder="Email"
          required
        />
        <input
          v-model="password"
          type="password"
          placeholder="Password"
          required
        />

        <button type="submit" :disabled="loading">
          <span v-if="!loading">🔐 Login</span>
          <span v-else class="loader"></span>
        </button>

        <p v-if="error" class="error">{{ error }}</p>
        <p v-if="success" class="success">✅ Login successful! Redirecting...</p>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";

const router = useRouter();
const email = ref("");
const password = ref("");
const loading = ref(false);
const error = ref("");
const success = ref(false);

async function login() {
  error.value = "";
  success.value = "";
  loading.value = true;

  try {
    const res = await fetch("http://127.0.0.1:8000/api/admin/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email: email.value,
        password: password.value
      })
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || "Invalid email or password");
    }

    // ✅ Save token as cookie (1-day expiration)
    const expires = new Date();
    expires.setDate(expires.getDate() + 1);
    document.cookie = `token=${data.access_token}; expires=${expires.toUTCString()}; path=/; Secure; SameSite=Strict`;

    success.value = true;
    setTimeout(() => router.push("/dashboard"), 1200);
  } catch (err) {
    error.value = "❌ " + err.message;
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
/* Page background */
.login-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #6a11cb, #2575fc);
}

/* Card */
.login-card {
  background: white;
  border-radius: 18px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
  padding: 40px;
  width: 340px;
  text-align: center;
  animation: fadeIn 0.6s ease-out;
}

/* Title */
.title {
  font-size: 22px;
  font-weight: 700;
  margin-bottom: 25px;
  color: #333;
}

/* Input fields */
.login-form input {
  width: 100%;
  padding: 12px 15px;
  margin-bottom: 15px;
  border: 1px solid #ccc;
  border-radius: 10px;
  font-size: 15px;
  transition: 0.25s;
}
.login-form input:focus {
  border-color: #2575fc;
  box-shadow: 0 0 6px rgba(37, 117, 252, 0.3);
  outline: none;
}

/* Button */
button {
  width: 100%;
  padding: 12px;
  border: none;
  background: linear-gradient(135deg, #6a11cb, #2575fc);
  color: white;
  font-size: 16px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s;
}
button:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 12px rgba(0, 0, 0, 0.2);
}
button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

/* Loader animation */
.loader {
  display: inline-block;
  width: 18px;
  height: 18px;
  border: 3px solid white;
  border-radius: 50%;
  border-top-color: transparent;
  animation: spin 0.8s linear infinite;
}

/* Messages */
.error {
  color: #ff3b3b;
  margin-top: 10px;
}
.success {
  color: #1cb14b;
  margin-top: 10px;
}

/* Animations */
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
