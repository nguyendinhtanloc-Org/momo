const scenarios = {
  legitimate: {
    name: 'Giao dịch hợp lệ',
    transaction: {
      sender_id: 'user_001',
      recipient_id: 'friend_001',
      amount: 200000,
      signals: {
        new_recipient: false,
        high_inflow_velocity: false,
        rapid_withdrawal: false,
        external_qr_or_link: false
      }
    },
    decision: {
      transaction_id: 'tx_legitimate_001',
      risk_score: 0,
      risk_band: 'low_risk',
      policy_action: 'low_risk',
      reasons: [],
      policy_version: 'v0.1.0',
      prototype: true
    }
  },
  newRecipient: {
    name: 'Người nhận mới',
    transaction: {
      sender_id: 'user_001',
      recipient_id: 'shop_001',
      amount: 500000,
      signals: {
        new_recipient: true,
        high_inflow_velocity: false,
        rapid_withdrawal: false,
        external_qr_or_link: false
      }
    },
    decision: {
      transaction_id: 'tx_new_recipient_001',
      risk_score: 18,
      risk_band: 'low_risk',
      policy_action: 'low_risk',
      reasons: [
        {
          code: 'NEW_RECIPIENT',
          weight: 18,
          evidence: 'Người nhận chưa từng giao dịch với người gửi'
        }
      ],
      policy_version: 'v0.1.0',
      prototype: true
    }
  },
  mule: {
    name: 'Tài khoản trung gian',
    transaction: {
      sender_id: 'user_001',
      recipient_id: 'recipient_001',
      amount: 5000000,
      signals: {
        new_recipient: true,
        high_inflow_velocity: true,
        rapid_withdrawal: true,
        external_qr_or_link: false
      }
    },
    decision: {
      transaction_id: 'tx_mule_001',
      risk_score: 70,
      risk_band: 'high_risk',
      policy_action: 'hold_for_review',
      reasons: [
        {
          code: 'NEW_RECIPIENT',
          weight: 18,
          evidence: 'Người nhận chưa từng giao dịch với người gửi'
        },
        {
          code: 'HIGH_INFLOW_VELOCITY',
          weight: 28,
          evidence: 'Người nhận có nhiều nguồn tiền mới trong thời gian ngắn'
        },
        {
          code: 'RAPID_WITHDRAWAL',
          weight: 24,
          evidence: 'Tiền có dấu hiệu được rút nhanh sau khi nhận'
        }
      ],
      policy_version: 'v0.1.0',
      prototype: true
    }
  },
  triangularDispute: {
    name: 'Tranh chấp tam giác',
    transaction: {
      sender_id: 'user_002',
      recipient_id: 'shop_002',
      amount: 3000000,
      signals: {
        new_recipient: true,
        high_inflow_velocity: false,
        rapid_withdrawal: false,
        external_qr_or_link: true
      }
    },
    decision: {
      transaction_id: 'tx_dispute_001',
      risk_score: 34,
      risk_band: 'low_risk',
      policy_action: 'cooling_off',
      reasons: [
        {
          code: 'NEW_RECIPIENT',
          weight: 18,
          evidence: 'Người nhận chưa từng giao dịch với người gửi'
        },
        {
          code: 'EXTERNAL_QR_OR_LINK',
          weight: 16,
          evidence: 'Giao dịch bắt đầu từ QR hoặc liên kết ngoài luồng quen thuộc'
        }
      ],
      policy_version: 'v0.1.0',
      prototype: true
    }
  }
};

const recipients = {
  saved: [
    {
      id: 'friend_minh',
      name: 'Trần Tuấn Minh',
      maskedAccount: '**** 4567',
      bankLabel: 'Ví SafePay Demo',
      tag: 'Đã lưu · Bạn thân',
      defaultAmount: 200000,
      defaultNote: 'Tiền ăn trưa nhóm',
      signals: {
        new_recipient: false,
        high_inflow_velocity: false,
        rapid_withdrawal: false,
        external_qr_or_link: false
      }
    },
    {
      id: 'shop_xanh',
      name: 'Cửa hàng Xanh',
      maskedAccount: '**** 8821',
      bankLabel: 'Tài khoản demo',
      tag: 'Người nhận mới',
      defaultAmount: 2500000,
      defaultNote: 'Thanh toán đơn hàng gia dụng',
      signals: {
        new_recipient: true,
        high_inflow_velocity: false,
        rapid_withdrawal: false,
        external_qr_or_link: false
      }
    },
    {
      id: 'shop_demo',
      name: 'Shop Demo',
      maskedAccount: '**** 1234',
      bankLabel: 'Tài khoản demo',
      tag: 'Người nhận mới · Chưa xác thực',
      defaultAmount: 8000000,
      defaultNote: 'Xác minh tài khoản',
      signals: {
        new_recipient: true,
        high_inflow_velocity: true,
        rapid_withdrawal: false,
        external_qr_or_link: false
      }
    }
  ],
  qrFixtures: [
    {
      id: 'qr_verify_account',
      name: 'Shop Demo (QR xác minh)',
      maskedAccount: '**** 1234',
      bankLabel: 'QR fixture mô phỏng',
      tag: 'QR từ tin nhắn lạ',
      defaultAmount: 8000000,
      defaultNote: 'Xác minh tài khoản',
      defaultDocFixture: 'qr_verify_fake',
      signals: {
        new_recipient: true,
        high_inflow_velocity: true,
        rapid_withdrawal: false,
        external_qr_or_link: true
      }
    },
    {
      id: 'qr_shop_invoice',
      name: 'Cửa hàng Xanh (QR hóa đơn)',
      maskedAccount: '**** 8821',
      bankLabel: 'QR fixture mô phỏng',
      tag: 'QR thanh toán ngoài luồng',
      defaultAmount: 3000000,
      defaultNote: 'Đặt cọc đơn hàng',
      defaultDocFixture: 'bill_amount_mismatch',
      signals: {
        new_recipient: true,
        high_inflow_velocity: false,
        rapid_withdrawal: false,
        external_qr_or_link: true
      }
    }
  ]
};

const documentFixtures = [
  {
    id: 'qr_verify_fake',
    label: 'QR xác minh tài khoản giả',
    documentType: 'qr',
    filename: 'fixture-qr-xac-minh-tai-khoan.png',
    summary: 'Ảnh QR yêu cầu chuyển gấp trong 5 phút để xác minh tài khoản, số tiền trên chứng từ ghi 5.000.000đ.'
  },
  {
    id: 'bill_amount_mismatch',
    label: 'Bill lệch số tiền',
    documentType: 'bill',
    filename: 'fixture-bill-lech-so-tien.txt',
    summary: 'Hóa đơn ghi 2.500.000đ nhưng số tiền đang nhập chuyển cao hơn nhiều.'
  },
  {
    id: 'contract_recipient_mismatch',
    label: 'Hợp đồng không khớp người nhận',
    documentType: 'contract',
    filename: 'fixture-hop-dong-khac-nguoi-nhan.pdf',
    summary: 'Hợp đồng ghi Công ty TNHH An Bình nhưng tài khoản nhận lại là cá nhân khác.'
  },
  {
    id: 'evasive_scam_note',
    label: 'Tin nhắn nói vòng né từ khóa (Test AI)',
    documentType: 'message',
    filename: 'fixture-tin-nhan-ne-tu-khoa.txt',
    summary: 'Cố tình né sạch từ khóa cứng và ghi "5 triệu" bằng chữ để chứng minh AI đọc hiểu ý định thao túng.'
  },
  {
    id: 'clean_invoice',
    label: 'Hóa đơn khớp thông tin (an toàn)',
    documentType: 'bill',
    filename: 'fixture-hoa-don-hop-le.txt',
    summary: 'Hóa đơn 200.000đ cho Minh, không có dấu hiệu thúc ép.'
  }
];

const goldenPathStory = {
  title: 'Bảo vệ người dùng khỏi QR xác minh tài khoản & chứng từ lệch tiền',
  recipient: recipients.qrFixtures[0],
  amount: 8000000,
  note: 'Xác minh tài khoản',
  fixtureId: 'qr_verify_fake'
};

window.SafePayScenarios = scenarios;
window.SafePayRecipients = recipients;
window.SafePayDocFixtures = documentFixtures;
window.SafePayGoldenPath = goldenPathStory;
