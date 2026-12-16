local done=false
emu.register_frame_done(function()
  if done then return end done=true
  local out=io.open("H:/satchd/Uno DX (English WIP)/mame/ports.txt","w")
  for tag,p in pairs(manager.machine.ioport.ports) do for name,fld in pairs(p.fields) do out:write(tag.." | "..name.."\n") end end
  for tag,dev in pairs(manager.machine.devices) do for sn,sp in pairs(dev.spaces or {}) do out:write("SPACE "..tag.." "..sn.."\n") end end
  for k,r in pairs(manager.machine.memory.regions) do out:write("REGION "..k.." "..r.size.."\n") end
  for k,r in pairs(manager.machine.memory.shares) do out:write("SHARE "..k.." "..r.size.."\n") end
  out:close(); manager.machine:exit()
end)
