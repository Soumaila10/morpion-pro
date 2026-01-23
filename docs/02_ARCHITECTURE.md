# Architecture du Projet Morpion Pro

## Schéma des Collections MongoDB

### Games Collection (`games`)
Stocke les états des parties.

```json
{
  "_id": "ObjectId",
  "size": "int (3, 5, 8)",
  "board": "Array[Array[String]] (e.g., [['X', '', ''], ...])",
  "players": {
    "player1": "String (Username or ID)",
    "player2": "String (Optional)"
  },
  "status": "String ('waiting', 'in_progress', 'finished')",
  "winner": "String (Optional)",
  "created_at": "Timestamp"
}
```

### Users Collection (`users`)
Stocke les informations utilisateurs.

```json
{
  "_id": "ObjectId",
  "username": "String",
  "password_hash": "String",
  "stats": {
    "wins": "int",
    "losses": "int",
    "draws": "int"
  }
}
```
