const Vehicle = require("../models/Vehicle");

exports.handleEntry = async (req, res) => {
  try {
    const { plate, imagePath } = req.body;
    const entryTime = new Date();

    const existing = await Vehicle.findOne({ plate });
    if (existing) {
      return res.status(400).json({ message: "Vehicle already entered." });
    }

    const vehicle = new Vehicle({ plate, entryTime, imagePath });
    await vehicle.save();

    res.status(200).json({ message: "Vehicle entry recorded", plate, entryTime });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.handleExit = async (req, res) => {
  try {
    const { plate } = req.body;
    const vehicle = await Vehicle.findOne({ plate });

    if (!vehicle) {
      return res.status(404).json({ message: "Vehicle not found in records." });
    }

    const exitTime = new Date();
    const durationMs = exitTime - vehicle.entryTime;
    let durationHours = durationMs / (1000 * 60 * 60); // in hours
    if (durationHours < 1) durationHours = 1; // Minimum 1 hour

    const RATE_PER_HOUR = 20; // or whatever your rate is
    const amount = durationHours * RATE_PER_HOUR;

    await Vehicle.deleteOne({ plate });

    res.status(200).json({
      message: "Exit recorded. Please pay the amount.",
      plate,
      entryTime: vehicle.entryTime,
      exitTime,
      durationHours: durationHours.toFixed(2),
      amount
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};
