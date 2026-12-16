local f=0
emu.register_frame_done(function()
  f=f+1
  if f%300==0 then manager.machine.video:snapshot() end
  -- press start periodically after 40s
  local ioport=manager.machine.ioport
  if f>2400 and (f%120)<6 then
    for _,p in pairs(ioport.ports) do for _,fld in pairs(p.fields) do if fld.name:find("Start") and fld.name:find("1") then fld:set_value(1) end end end
  elseif f>2400 then
    for _,p in pairs(ioport.ports) do for _,fld in pairs(p.fields) do if fld.name:find("Start") and fld.name:find("1") then fld:set_value(0) end end end
  end
  if f>=7200 then manager.machine:exit() end
end)
