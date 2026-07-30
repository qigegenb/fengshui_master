import { View, Text, Input, ScrollView } from "@tarojs/components";
import Taro from "@tarojs/taro";
import { useState, useRef } from "react";
import { api } from "../../services/api";
import "./index.scss";

interface Message {
  role: "user" | "assistant";
  content: string;
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", content: "您好！我是AI风水师，可以为您解答命理、风水、择日等问题。请问有什么可以帮您的？" },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const sessionId = useRef<string | undefined>(undefined);
  const [quota, setQuota] = useState<number | null>(null);

  const handleSend = async () => {
    const msg = input.trim();
    if (!msg || loading) return;

    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: msg }]);
    setLoading(true);

    try {
      const res = await api.chat({
        session_id: sessionId.current,
        message: msg,
      });
      sessionId.current = res.session_id;
      setQuota(res.remaining_quota);
      setMessages((prev) => [...prev, { role: "assistant", content: res.reply }]);
    } catch {
      setMessages((prev) => [...prev, { role: "assistant", content: "抱歉，我暂时无法回答，请稍后再试。" }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View className="chat-page">
      {quota !== null && (
        <View className="quota-bar">
          <Text className="quota-text">剩余对话次数：{quota}</Text>
        </View>
      )}

      <ScrollView className="message-list" scrollY>
        {messages.map((m, i) => (
          <View className={`message-row ${m.role}`} key={i}>
            <View className={`bubble ${m.role}`}>
              <Text className="bubble-text">{m.content}</Text>
            </View>
          </View>
        ))}
        {loading && (
          <View className="message-row assistant">
            <View className="bubble assistant">
              <Text className="bubble-text typing">正在思考...</Text>
            </View>
          </View>
        )}
      </ScrollView>

      <View className="input-bar">
        <Input
          className="chat-input"
          value={input}
          onInput={(e) => setInput(e.detail.value)}
          placeholder="输入您的问题..."
          confirmType="send"
          onConfirm={handleSend}
        />
        <View className={`send-btn ${loading ? "disabled" : ""}`} onClick={handleSend}>
          <Text className="send-text">发送</Text>
        </View>
      </View>
    </View>
  );
}
