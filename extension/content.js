const sidebar = document.createElement("iframe");

const videoId =
  new URL(window.location.href)
  .searchParams.get("v");

  sidebar.onload = () => {

    sidebar.contentWindow.postMessage(
        {
            type: "VIDEO_ID",
            videoId
        },
        "*"
    );
};

sidebar.src =
chrome.runtime.getURL("sidebar.html");

sidebar.style.position = "fixed";
sidebar.style.top = "0";
sidebar.style.right = "0";
sidebar.style.width = "400px";
sidebar.style.height = "100vh";
sidebar.style.zIndex = "999999";

document.body.appendChild(sidebar);