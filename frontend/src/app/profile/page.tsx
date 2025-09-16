"use client";

import { useAuth } from "@/contexts/AuthContext";
import { getUser } from "@/lib/api";
import { useEffect, useState } from "react";

interface User {
  id: string;
  email: string;
  createdAt: string;
}

import withAuth from "@/components/withAuth";

function ProfilePage() {
  const { token, logout } = useAuth();
  const [user, setUser] = useState<User | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (token) {
      const fetchUser = async () => {
        try {
          const userData = await getUser(token);
          setUser(userData);
        } catch (err) {
          setError("Failed to fetch user data");
        }
      };
      fetchUser();
    }
  }, [token]);

  if (error) {
    return <p>{error}</p>;
  }

  if (!user) {
    return <p>Loading...</p>;
  }

  return (
    <div>
      <h1>Profile</h1>
      <p>Email: {user.email}</p>
      <p>Joined: {new Date(user.createdAt).toLocaleDateString()}</p>
      <button onClick={logout}>Logout</button>
    </div>
  );
}

export default withAuth(ProfilePage);