import { PropsWithChildren } from "react";
import { useLaunch } from "@tarojs/taro";
import "./app.scss";

function App({ children }: PropsWithChildren<unknown>) {
  useLaunch(() => {
    console.log("风水大师小程序启动");
  });

  return children;
}

export default App;
