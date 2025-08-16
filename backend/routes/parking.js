const express = require("express");
const router = express.Router();
const { handleEntry, handleExit } = require("../controllers/parkingController");

router.post("/entry", handleEntry);
router.post("/exit", handleExit);

module.exports = router;