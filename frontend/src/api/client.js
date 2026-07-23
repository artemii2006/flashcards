const BASE = "http://localhost:8000";

export async function getDecks() {
  const response = await fetch(`${BASE}/decks`);
  if (!response.ok) throw new Error("Failed to load decks");
  return response.json();
}

export async function createDeck(data) {
    const response = await fetch(`${BASE}/decks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error("Failed to create deck");
    return response.json();
  }


export async function getCards(deckId) {
    const response = await fetch(`${BASE}/decks/${deckId}/cards`);
    if (!response.ok) throw new Error("Failed to load cards");
    return response.json();
  }

export async function createCard(deckId, data) {
    const response = await fetch(`${BASE}/decks/${deckId}/cards`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error("Failed to create card");
    return response.json();
  }

  export async function checkAnswer(cardId, answer) {
    const response = await fetch(`${BASE}/cards/${cardId}/check`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answer }),
    });
    if (!response.ok) throw new Error("Failed to check answer");
    return response.json();
  }

  export async function recordResult(cardId, correct) {
    const response = await fetch(`${BASE}/results`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ card_id: cardId, correct }),
    });
    if (!response.ok) throw new Error("Failed to record result");
    return response.json();
  }

  export async function getStats(deckId) {
    const response = await fetch(`${BASE}/decks/${deckId}/stats`);
    if (!response.ok) throw new Error("Failed to load stats");
    return response.json();
  }

  export async function importDeck(data) {
    const response = await fetch(`${BASE}/decks/import`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error("Failed to import deck");
    return response.json();
  }

  export async function deleteCard(cardId) {
    const response = await fetch(`${BASE}/cards/${cardId}`, { method: "DELETE" });
    if (!response.ok) throw new Error("Failed to delete card");
    return response.json();
  }

  export async function deleteDeck(deckId) {
    const response = await fetch(`${BASE}/decks/${deckId}`, { method: "DELETE" });
    if (!response.ok) throw new Error("Failed to delete deck");
    return response.json();
  }