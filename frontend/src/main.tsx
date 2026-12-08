import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { HttpNetworkRepository } from "./infrastructure/httpNetworkRepository";
import { App } from "./presentation/App";
import "./styles.css";

// Composition root do frontend: aqui escolhemos a implementação do repositório.
const repository = new HttpNetworkRepository(import.meta.env.VITE_API_URL ?? "/api/v1");

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App repository={repository} />
  </StrictMode>,
);
