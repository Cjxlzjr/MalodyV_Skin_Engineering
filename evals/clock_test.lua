-- Run from a trusted copy of the fixture directory. No MalodyV host needed.
package.path = "./?.lua"
local now = 0
Game = { Time = function() return now end }
dofile("main.lua")
local clock = require("report.clock")
Init()
local hit = {time=991, note=7}
OnHit(hit)
local function step(t, count)
    now = t
    Update()
    assert(clock.count == count, "time="..t.." expected="..count.." observed="..clock.count)
end
step(1000,0)
step(960,0)
step(901,0)
step(900,1)
step(850,1)
step(999,1)
step(890,1)
assert(clock.peak == 1000 and clock.trough == 850)
step(1000,1)
step(900,2)
step(1200,2)
step(1100,3)
assert(#clock.hits == 1 and clock.hits[1] == hit and hit.time == 991 and hit.note == 7)
Init()
assert(#clock.hits == 0 and clock.count == 0 and clock.peak == nil and clock.trough == nil)
step(200,0)
step(100,1)
print("clock checks passed")
