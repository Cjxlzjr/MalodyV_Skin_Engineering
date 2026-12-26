local M = {}
function M.reset()
    M.hits, M.count, M.peak, M.trough = {}, 0, nil, nil
end
function M.hit(e) table.insert(M.hits,e) end
function M.sample(t)
    if not M.peak or t >= M.peak then
        M.peak, M.trough = t,t
    else
        M.trough = math.min(M.trough,t)
        if M.peak - M.trough >= 100 then M.count = M.count + 1 end
        M.peak = t
    end
end
return M
