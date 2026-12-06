/* ==================================================================
   61-ota.js —— 维护（清残影 / 恢复出厂）
   R1.4.3 起固件改为单槽分区，网页 OTA 升级整体移除；
   本文件只保留与升级无关的设备维护入口。
   ================================================================== */
$("clearBtn").addEventListener("click", function(){
  /* R1.4.1：清残影已改为后台执行 —— 固件立刻回 202，不再把 httpd 占死 60 秒。
     完成与否靠 /api/info 的 clearing 字段判断，不猜秒数。 */
  msg("残影清理已开始（约 30~60 秒，期间不要上传）…", "");
  fetch(api("/api/clear?cycles=2"), { method: "POST" }).then(function(r){
    if (!r.ok){ msg("清理失败：HTTP " + r.status, "err"); return; }
    waitIdleFlag("clearing", function(){ msg("残影清理已完成", "ok"); });
  }).catch(function(){ msg("清理请求失败：请确认已连接设备热点", "err"); });
});
$("factory").addEventListener("click", function(){
  if (!confirm("恢复出厂设置？热点与全部设置会清除。")) return;
  fetch(api("/api/factory"), { method: "POST" }).then(function(){
    msg("已恢复出厂，设备重启中…", "ok");
  });
});
