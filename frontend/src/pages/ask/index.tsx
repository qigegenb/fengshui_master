/**
 * 追问大师页 - 聊天式 UI
 * 带原始报告上下文继续提问
 */

import { useState, useEffect } from "react";
import { View, Text, Input, ScrollView } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { api } from "../../services/api";
import { useStore } from "../../stores";
import TaijiLoader from "../../components/TaijiLoader";
import "./index.scss";

interface ChatMsg {
  role: "user" | "master";
  text: string;
}

export default function Ask() {
  const { reportId } = useStore();
  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [scrollTo, setScrollTo] = useState("");

  const scrollToBottom = () => {
    setTimeout(() => setScrollTo("chat-bottom"), 100);
  };

  useEffect(() => {
    if (!reportId) {
      Taro.showToast({ title: "请先生成报告", icon: "none" });
      setTimeout(() => Taro.navigateBack(), 1500);
      return;
    }
    setMessages([
      {
        role: "master",
        text: "您好，关于您的风水报告，有什么疑问都可以问我。例如：卧室在东南方怎么办？",
      },
    ]);
  }, [reportId]);

  const handleSend = async () => {
    if (!input.trim() || loading || !reportId) return;
    const question = input.trim();
    setMessages((prev) => [...prev, { role: "user", text: question }]);
    setInput("");
    setLoading(true);

    try {
      const res = await api.ask(reportId, question);
      setMessages((prev) => [...prev, { role: "master", text: res.answer }]);
      scrollToBottom();
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "master", text: "抱歉，网络异常，请稍后再试。" },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View className="ask-page">
      <ScrollView
        className="chat-list"
        scrollY
        scrollIntoView={scrollTo}
        style={{ height: "calc(100vh - 120px)" }}
      >
        {messages.map((msg, i) => (
          <View key={i} className={`chat-bubble ${msg.role}`}>
            {msg.role === "master" && <Text className="avatar">师</Text>}
            <View className="bubble-content">
              <Text>{msg.text}</Text>
            </View>
          </View>
        ))}
        {loading && (
          <View className="chat-bubble master">
            <Text className="avatar">师</Text>
            <View className="bubble-content typing typing-taiji">
              <TaijiLoader size="sm" />
              <Text>正在推演...</Text>
            </View>
          </View>
        )}
        <View id="chat-bottom" style={{ height: "1px" }} />
      </ScrollView>

      <View className="input-bar">
        <Input
          className="chat-input"
          value={input}
          onInput={(e) => setInput(e.detail.value)}
          onConfirm={handleSend}
          placeholder="输入您的问题..."
          confirmType="send"
        />
        <View className={`send-btn ${input.trim() ? "active" : ""}`} onClick={handleSend}>
          <Text>发送</Text>
        </View>
      </View>
    </View>
  );
}
