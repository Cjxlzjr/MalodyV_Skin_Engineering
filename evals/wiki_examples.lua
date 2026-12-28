-- Run from the repository root on trusted checkout contents only.
local function snippet(file, env, extra)
    local f = assert(io.open("references/" .. file .. ".md", "r"))
    local text = f:read("*a"):gsub("\r\n","\n")
    f:close()
    local code = assert(text:match("```lua\n(.-)\n```"))
    return assert(load(code .. (extra or ""), file, "t", env))()
end

local env, seen = {}, {}
snippet("editor-visual-skin", env)
local visual = {}
function visual:SetColor(part, r, g, b)
    assert(g == 180 and b == 230)
    seen[part] = r
end
env.OnEditorNote({beatDenom=4, time=0, endtime=10}, visual)
assert(seen.head == 255 and seen.body == 255 and seen.tail == 255 and not seen.main)
env.OnEditorNote({time=10}, visual)
assert(seen.main == 150)

local visit = snippet("xlua-runtime-contracts", {}, "\nreturn visitMatches")
local ids = {}
local function record(id) ids[#ids+1] = id end
visit(nil, record)
visit({Length=0}, record)
local notes = setmetatable({Length=3, [0]={nid=1}, [1]={nid=2}, [2]={nid=3}},
    {__index=function(t,i) assert(i < t.Length, "out of bounds") end})
visit(notes, record)
notes[0], notes[1] = {nid=4}, nil
visit(notes, record)
assert(table.concat(ids, ",") == "1,2,3,4")
print("Wiki example mocks passed")
