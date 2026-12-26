local clock = require("report.clock")
function Init() clock.reset() end
function Update() clock.sample(Game:Time()) end
function OnHit(e) clock.hit(e) end
