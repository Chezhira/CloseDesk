from streamlit.testing.v1 import AppTest
a=AppTest.from_file('app.py').run(timeout=20)
assert not a.exception and a.success
for i in [1,2,3,0]:
    a.radio[0].set_value(a.radio[0].options[i]).run()
    a.button[0].click().run()
    assert not a.exception
    assert [a.success,a.warning,a.error,a.warning][i]
print("All scenarios passed")
