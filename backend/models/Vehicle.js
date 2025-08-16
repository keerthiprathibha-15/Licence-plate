const mongoose = require("mongoose");

const VehicleSchema = new mongoose.Schema({
  plate: { type: String, required: true, unique: true },
  entryTime: { type: Date, required: true },
  imagePath: { type: String, required: false }
});

module.exports = mongoose.model("Vehicle", VehicleSchema);
