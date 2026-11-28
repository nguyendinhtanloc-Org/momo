const scenarios = {
  legitimate: {
    name: 'Giao dịch hợp lệ',
    transaction: {
      sender_id: 'user_001', recipient_id: 'friend_001', amount: 200000,
      signals: { new_recipient: false, high_inflow_velocity: false, rapid_withdrawal: false, external_qr_or_link: false }
    },
    decision: {
      transaction_id: 'tx_legitimate_001', risk_score: 0, risk_band: 'low_risk', policy_action: 'low_risk',
      reasons: [], policy_version: 'v0.1.0', prototype: true
    }
  },
  newRecipient: {
    name: 'Người nhận mới',
    transaction: {
      sender_id: 'user_001', recipient_id: 'shop_001', amount: 500000,
      signals: { new_recipient: true, high_inflow_velocity: false, rapid_withdrawal: false, external_qr_or_link: false }
    },
    decision: {
      transaction_id: 'tx_new_recipient_001', risk_score: 18, risk_band: 'low_risk', policy_action: 'low_risk',
      reasons: [{ code: 'NEW_RECIPIENT', weight: 18, evidence: 'Người nhận chưa từng giao dịch với người gửi' }],
      policy_version: 'v0.1.0', prototype: true
    }
  },
  mule: {
    name: 'Tài khoản trung gian',
    transaction: {
      sender_id: 'user_001', recipient_id: 'recipient_001', amount: 5000000,
      signals: { new_recipient: true, high_inflow_velocity: true, rapid_withdrawal: true, external_qr_or_link: false }
    },
    decision: {
      transaction_id: 'tx_mule_001', risk_score: 70, risk_band: 'high_risk', policy_action: 'hold_for_review',
      reasons: [
        { code: 'NEW_RECIPIENT', weight: 18, evidence: 'Người nhận chưa từng giao dịch với người gửi' },
        { code: 'HIGH_INFLOW_VELOCITY', weight: 28, evidence: 'Người nhận có nhiều nguồn tiền mới trong thời gian ngắn' },
        { code: 'RAPID_WITHDRAWAL', weight: 24, evidence: 'Tiền có dấu hiệu được rút nhanh sau khi nhận' }
      ],
      policy_version: 'v0.1.0', prototype: true
    }
  },
  triangularDispute: {
    name: 'Tranh chấp tam giác',
    transaction: {
      sender_id: 'user_002', recipient_id: 'shop_002', amount: 3000000,
      signals: { new_recipient: true, high_inflow_velocity: false, rapid_withdrawal: false, external_qr_or_link: true }
    },
    decision: {
      transaction_id: 'tx_dispute_001', risk_score: 34, risk_band: 'low_risk', policy_action: 'cooling_off',
      reasons: [
        { code: 'NEW_RECIPIENT', weight: 18, evidence: 'Người nhận chưa từng giao dịch với người gửi' },
        { code: 'EXTERNAL_QR_OR_LINK', weight: 16, evidence: 'Giao dịch bắt đầu từ QR hoặc liên kết ngoài luồng quen thuộc' }
      ],
      policy_version: 'v0.1.0', prototype: true
    }
  }
};

window.SafePayScenarios = scenarios;
